"""
CropGuard AI — API Routes
All REST endpoints for the crop disease detection pipeline.
"""

import time
import uuid
import json
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db
from api.schemas import (
    AnalysisResponse, ImageResult, DetectionResult, Visualization,
    HealthResponse, ErrorResponse, ReportResponse,
    ScanHistoryResponse, AnalyticsResponse,
)
from services.image_preprocessor import preprocess_image, validate_image
from services.disease_detector import detect_disease
from services.weather_service import fetch_weather
from services.risk_calculator import calculate_risk_score
from services.recommendation_engine import generate_recommendations
from services.report_generator import generate_report
from services import history_service
from utils.heatmap import generate_heatmap_overlay

router = APIRouter()


# ---------------------------------------------------------------------------
# POST /api/analyze — Main analysis pipeline
# ---------------------------------------------------------------------------
@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_images(
    images: list[UploadFile] = File(..., description="1-5 crop field images"),
    location: str = Form(default="New Delhi", description="City name or lat,lon"),
    crop_type: str = Form(default="rice", description="Crop type"),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload image(s) and run the full analysis pipeline:
    preprocess -> detect -> weather -> risk -> recommend.
    """
    start_time = time.time()
    scan_id = str(uuid.uuid4())

    # --- Validate batch size ---
    if len(images) > settings.MAX_BATCH_SIZE:
        raise HTTPException(
            status_code=400,
            detail={
                "error": f"Maximum {settings.MAX_BATCH_SIZE} images per upload.",
                "code": "BATCH_TOO_LARGE",
            },
        )

    if not images:
        raise HTTPException(
            status_code=400,
            detail={"error": "No image files provided", "code": "MISSING_IMAGES"},
        )

    # --- Process each image ---
    image_results: list[ImageResult] = []

    for upload_file in images:
        image_id = str(uuid.uuid4())[:8]

        # 1. Validate
        validation = await validate_image(upload_file)
        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail={"error": validation["message"], "code": validation["code"]},
            )

        # 2. Save original
        original_filename = upload_file.filename or f"image_{image_id}.jpg"
        save_path = Path(settings.UPLOAD_DIR) / f"{image_id}_{original_filename}"
        content = await upload_file.read()
        save_path.write_bytes(content)

        # 3. Preprocess
        preprocessed, original_image = preprocess_image(
            str(save_path), settings.MODEL_INPUT_SIZE
        )

        # 4. Disease detection
        detection = detect_disease(
            preprocessed,
            original_image,
            settings.CONFIDENCE_THRESHOLD,
        )

        # 5. Generate heatmap overlay
        heatmap_path, annotated_path = generate_heatmap_overlay(
            str(save_path),
            original_image,
            detection,
            image_id,
            settings.OUTPUT_DIR,
        )

        # 6. Assemble image result
        image_results.append(
            ImageResult(
                image_id=image_id,
                original_filename=original_filename,
                detection=DetectionResult(
                    label=detection["label"],
                    disease_type=detection.get("disease_type"),
                    confidence=detection["confidence"],
                    severity=detection["severity"],
                    infection_ratio=detection["infection_ratio"],
                    infected_zones=detection.get("infected_zones", 1),
                    vegetation_index=detection.get("vegetation_index", 0.0),
                    vegetation_indices=detection.get("vegetation_indices", {}),
                    class_probabilities=detection.get("class_probabilities", {}),
                ),
                visualizations=Visualization(
                    original_url=f"/static/uploads/{save_path.name}",
                    heatmap_url=f"/static/outputs/{Path(heatmap_path).name}",
                    annotated_url=f"/static/outputs/{Path(annotated_path).name}",
                ),
            )
        )

    # --- Aggregate severity from first (or worst) image ---
    worst_severity = "Healthy"
    severity_order = {"Healthy": 0, "Low": 1, "Medium": 2, "High": 3}
    for r in image_results:
        if severity_order.get(r.detection.severity, 0) > severity_order.get(worst_severity, 0):
            worst_severity = r.detection.severity

    # --- Weather ---
    weather_data = await fetch_weather(location)

    # --- Risk ---
    risk_data = None
    if weather_data:
        current_weather = {
            "temperature": weather_data.current.temperature,
            "humidity": weather_data.current.humidity,
            "precipitation": weather_data.current.precipitation,
            "wind_speed": weather_data.current.wind_speed,
            "rain_probability": (
                weather_data.forecast[0].rain_probability
                if weather_data.forecast
                else 0
            ),
        }
        risk_data = calculate_risk_score(current_weather, worst_severity, weather_data.forecast)

    # --- Recommendations ---
    recommendations = generate_recommendations(
        worst_severity,
        risk_data.risk_level_current if risk_data else "Low",
        image_results[0].detection.disease_type if image_results else None,
    )

    # --- Report ---
    processing_time_ms = int((time.time() - start_time) * 1000)
    report = generate_report(
        scan_id=scan_id,
        location=location,
        image_results=image_results,
        weather=weather_data,
        risk=risk_data,
        recommendations=recommendations,
    )

    # --- Build response ---
    result_data = AnalysisResponse(
        scan_id=scan_id,
        status="complete",
        processing_time_ms=processing_time_ms,
        location=location,
        results=image_results,
        weather=weather_data,
        risk=risk_data,
        recommendations=recommendations,
        report=report,
    )

    # --- Persist to SQLite ---
    try:
        analysis_dict = json.loads(result_data.model_dump_json())
        analysis_dict["crop_type"] = crop_type
        await history_service.save_scan(db, analysis_dict)
    except Exception as e:
        print(f"[WARN] Failed to persist scan: {e}")

    # --- Save result JSON (file backup) ---
    result_path = Path(settings.RESULTS_DIR) / f"{scan_id}.json"
    result_path.write_text(result_data.model_dump_json(indent=2), encoding="utf-8")

    return result_data


# ---------------------------------------------------------------------------
# GET /api/history — Paginated scan history
# ---------------------------------------------------------------------------
@router.get("/history", response_model=ScanHistoryResponse)
async def get_history(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=50, description="Items per page"),
    search: str = Query("", description="Search by location or disease"),
    db: AsyncSession = Depends(get_db),
):
    """Return paginated scan history with optional search."""
    return await history_service.list_scans(db, page=page, limit=limit, search=search)


# ---------------------------------------------------------------------------
# GET /api/history/{scan_id} — Get a single scan's full details
# ---------------------------------------------------------------------------
@router.get("/history/{scan_id}")
async def get_scan_detail(scan_id: str, db: AsyncSession = Depends(get_db)):
    """Retrieve a complete scan record by UUID for dashboard reload."""
    result = await history_service.get_scan(db, scan_id)
    if not result:
        raise HTTPException(status_code=404, detail="Scan not found")
    return result


# ---------------------------------------------------------------------------
# DELETE /api/history/{scan_id} — Delete a scan
# ---------------------------------------------------------------------------
@router.delete("/history/{scan_id}")
async def delete_scan(scan_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a scan and all associated data."""
    deleted = await history_service.delete_scan(db, scan_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Scan not found")
    return {"status": "deleted", "scan_id": scan_id}


# ---------------------------------------------------------------------------
# GET /api/analytics — Aggregate stats
# ---------------------------------------------------------------------------
@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(db: AsyncSession = Depends(get_db)):
    """Return aggregate analytics: total scans, disease distribution, etc."""
    return await history_service.get_analytics(db)


# ---------------------------------------------------------------------------
# GET /api/images/{image_id}/{type} — Serve processed images
# ---------------------------------------------------------------------------
@router.get("/images/{image_id}/{img_type}")
async def get_image(image_id: str, img_type: str):
    """Retrieve original, heatmap, or annotated image."""
    if img_type == "original":
        directory = Path(settings.UPLOAD_DIR)
    elif img_type in ("heatmap", "annotated"):
        directory = Path(settings.OUTPUT_DIR)
    else:
        raise HTTPException(status_code=400, detail="Invalid image type")

    # Find the file matching the image_id prefix
    for file_path in directory.iterdir():
        if file_path.name.startswith(image_id) and img_type in file_path.name:
            return FileResponse(str(file_path))

    # If type is original, match by image_id prefix only
    if img_type == "original":
        for file_path in directory.iterdir():
            if file_path.name.startswith(image_id):
                return FileResponse(str(file_path))

    raise HTTPException(status_code=404, detail="Image not found")


# ---------------------------------------------------------------------------
# GET /api/samples — List demo sample images
# ---------------------------------------------------------------------------
@router.get("/samples")
async def list_samples():
    """Return list of available sample images for demo mode."""
    samples_dir = Path("./data/samples")
    if not samples_dir.exists():
        return {"samples": []}

    samples = []
    for f in sorted(samples_dir.iterdir()):
        if f.suffix.lower() in (".jpg", ".jpeg", ".png"):
            samples.append({
                "filename": f.name,
                "url": f"/static/samples/{f.name}",
                "label": f.stem.replace("_", " ").title(),
            })

    return {"samples": samples}


# ---------------------------------------------------------------------------
# GET /api/health — System health check
# ---------------------------------------------------------------------------
@router.get("/health", response_model=HealthResponse)
async def health_check():
    """System health check."""
    return HealthResponse(
        status="healthy",
        model_loaded=True,
        weather_api="connected",
        database="connected",
        version="1.0.0",
    )
