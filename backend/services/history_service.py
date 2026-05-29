"""
CropGuard AI — History Service
CRUD operations for scan persistence: save, retrieve, list, delete, analytics.
"""

import json
from sqlalchemy import select, func, desc, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models import Scan, ScanResult, WeatherSnapshot, RiskSnapshot


# ---------------------------------------------------------------------------
# Save a completed analysis to the database
# ---------------------------------------------------------------------------
async def save_scan(session: AsyncSession, analysis_data: dict) -> str:
    """
    Persist a full analysis response to SQLite.
    Returns the scan_id.
    """
    scan_id = analysis_data["scan_id"]

    # Determine worst severity across all image results
    severity_order = {"Healthy": 0, "Low": 1, "Medium": 2, "High": 3}
    worst = {"label": "Healthy", "disease_type": None, "severity": "Healthy", "confidence": 0.0}
    for r in analysis_data.get("results", []):
        det = r.get("detection", r)  # handle both dict and nested
        if severity_order.get(det.get("severity", "Healthy"), 0) > severity_order.get(worst["severity"], 0):
            worst = {
                "label": det.get("label", "Healthy"),
                "disease_type": det.get("disease_type"),
                "severity": det.get("severity", "Healthy"),
                "confidence": det.get("confidence", 0.0),
            }

    # 1. Create Scan record
    scan = Scan(
        scan_id=scan_id,
        location=analysis_data.get("location", "Unknown"),
        crop_type=analysis_data.get("crop_type", "rice"),
        status=analysis_data.get("status", "complete"),
        processing_time_ms=analysis_data.get("processing_time_ms", 0),
        worst_label=worst["label"],
        worst_disease_type=worst["disease_type"],
        worst_severity=worst["severity"],
        worst_confidence=worst["confidence"],
    )
    session.add(scan)

    # 2. Create ScanResult records
    for r in analysis_data.get("results", []):
        det = r.get("detection", r)
        vis = r.get("visualizations", {})
        result = ScanResult(
            scan_id=scan_id,
            image_id=r.get("image_id", ""),
            original_filename=r.get("original_filename", ""),
            label=det.get("label", "Healthy"),
            disease_type=det.get("disease_type"),
            confidence=det.get("confidence", 0.0),
            severity=det.get("severity", "Healthy"),
            infection_ratio=det.get("infection_ratio", 0.0),
            infected_zones=det.get("infected_zones", 1),
            original_url=vis.get("original_url", ""),
            heatmap_url=vis.get("heatmap_url", ""),
            annotated_url=vis.get("annotated_url", ""),
        )
        session.add(result)

    # 3. Create WeatherSnapshot
    weather = analysis_data.get("weather")
    if weather:
        current = weather.get("current", {})
        forecast_list = weather.get("forecast", [])
        ws = WeatherSnapshot(
            scan_id=scan_id,
            location=weather.get("location", ""),
            temperature=current.get("temperature", 0.0),
            humidity=current.get("humidity", 0),
            precipitation=current.get("precipitation", 0.0),
            wind_speed=current.get("wind_speed", 0.0),
            description=current.get("description", ""),
            is_fallback=1 if weather.get("is_fallback", False) else 0,
            forecast_json=forecast_list,
        )
        session.add(ws)

    # 4. Create RiskSnapshot
    risk = analysis_data.get("risk")
    if risk:
        rs = RiskSnapshot(
            scan_id=scan_id,
            risk_score=risk.get("risk_score", 0.0),
            risk_level=risk.get("risk_level_current", "Low"),
            risk_level_next_day=risk.get("risk_level_next_day", "Low"),
            trend=risk.get("risk_trend_3day", "Stable"),
            rationale=risk.get("rationale", ""),
            contributing_factors_json=risk.get("contributing_factors", []),
        )
        session.add(rs)

    await session.commit()
    return scan_id


# ---------------------------------------------------------------------------
# List scans (paginated + searchable)
# ---------------------------------------------------------------------------
async def list_scans(
    session: AsyncSession,
    page: int = 1,
    limit: int = 10,
    search: str = "",
) -> dict:
    """Return paginated scan history with optional location search."""
    offset = (page - 1) * limit

    # Base query
    query = select(Scan).order_by(desc(Scan.created_at))

    if search:
        query = query.where(
            or_(
                Scan.location.ilike(f"%{search}%"),
                Scan.worst_label.ilike(f"%{search}%"),
                Scan.worst_disease_type.ilike(f"%{search}%"),
            )
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    # Fetch page
    query = query.offset(offset).limit(limit)
    result = await session.execute(query)
    scans = result.scalars().all()

    items = []
    for s in scans:
        items.append({
            "scan_id": s.scan_id,
            "location": s.location,
            "crop_type": s.crop_type,
            "status": s.status,
            "processing_time_ms": s.processing_time_ms,
            "created_at": s.created_at.isoformat() if s.created_at else None,
            "worst_label": s.worst_label,
            "worst_disease_type": s.worst_disease_type,
            "worst_severity": s.worst_severity,
            "worst_confidence": s.worst_confidence,
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": max(1, (total + limit - 1) // limit),
    }


# ---------------------------------------------------------------------------
# Get a single scan with full details
# ---------------------------------------------------------------------------
async def get_scan(session: AsyncSession, scan_id: str) -> dict | None:
    """Retrieve a full scan record by UUID, including results, weather, risk."""
    query = (
        select(Scan)
        .options(
            selectinload(Scan.results),
            selectinload(Scan.weather),
            selectinload(Scan.risk),
        )
        .where(Scan.scan_id == scan_id)
    )
    result = await session.execute(query)
    scan = result.scalar_one_or_none()

    if not scan:
        return None

    # Reconstruct the AnalysisResponse-like dict
    image_results = []
    for r in scan.results:
        image_results.append({
            "image_id": r.image_id,
            "original_filename": r.original_filename,
            "detection": {
                "label": r.label,
                "disease_type": r.disease_type,
                "confidence": r.confidence,
                "severity": r.severity,
                "infection_ratio": r.infection_ratio,
                "infected_zones": r.infected_zones,
            },
            "visualizations": {
                "original_url": r.original_url,
                "heatmap_url": r.heatmap_url,
                "annotated_url": r.annotated_url,
            },
        })

    weather_data = None
    if scan.weather:
        w = scan.weather
        weather_data = {
            "location": w.location,
            "current": {
                "temperature": w.temperature,
                "humidity": w.humidity,
                "precipitation": w.precipitation,
                "wind_speed": w.wind_speed,
                "cloud_cover": 0,
                "description": w.description,
                "icon": "partly_cloudy",
            },
            "forecast": w.forecast_json or [],
            "is_fallback": bool(w.is_fallback),
        }

    risk_data = None
    if scan.risk:
        rk = scan.risk
        risk_data = {
            "risk_score": rk.risk_score,
            "risk_level_current": rk.risk_level,
            "risk_level_next_day": rk.risk_level_next_day,
            "risk_trend_3day": rk.trend,
            "rationale": rk.rationale,
            "contributing_factors": rk.contributing_factors_json or [],
        }

    return {
        "scan_id": scan.scan_id,
        "status": scan.status,
        "processing_time_ms": scan.processing_time_ms,
        "location": scan.location,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
        "results": image_results,
        "weather": weather_data,
        "risk": risk_data,
    }


# ---------------------------------------------------------------------------
# Delete a scan
# ---------------------------------------------------------------------------
async def delete_scan(session: AsyncSession, scan_id: str) -> bool:
    """Delete a scan and all associated records. Returns True if found."""
    query = select(Scan).where(Scan.scan_id == scan_id)
    result = await session.execute(query)
    scan = result.scalar_one_or_none()

    if not scan:
        return False

    await session.delete(scan)
    await session.commit()
    return True


# ---------------------------------------------------------------------------
# Analytics — aggregate stats
# ---------------------------------------------------------------------------
async def get_analytics(session: AsyncSession) -> dict:
    """Return aggregate analytics: total scans, disease distribution, etc."""
    # Total scans
    total_result = await session.execute(select(func.count(Scan.id)))
    total_scans = total_result.scalar() or 0

    # Severity distribution
    severity_query = (
        select(Scan.worst_severity, func.count(Scan.id))
        .group_by(Scan.worst_severity)
    )
    severity_result = await session.execute(severity_query)
    severity_dist = {row[0]: row[1] for row in severity_result.all()}

    # Disease type distribution (top 5)
    disease_query = (
        select(Scan.worst_disease_type, func.count(Scan.id))
        .where(Scan.worst_disease_type.isnot(None))
        .group_by(Scan.worst_disease_type)
        .order_by(desc(func.count(Scan.id)))
        .limit(5)
    )
    disease_result = await session.execute(disease_query)
    disease_dist = {row[0]: row[1] for row in disease_result.all()}

    # Location distribution (top 5)
    location_query = (
        select(Scan.location, func.count(Scan.id))
        .group_by(Scan.location)
        .order_by(desc(func.count(Scan.id)))
        .limit(5)
    )
    location_result = await session.execute(location_query)
    location_dist = {row[0]: row[1] for row in location_result.all()}

    # Average confidence
    avg_conf_result = await session.execute(
        select(func.avg(Scan.worst_confidence)).where(Scan.worst_confidence > 0)
    )
    avg_confidence = round(avg_conf_result.scalar() or 0, 2)

    # Recent scans (last 5)
    recent_query = select(Scan).order_by(desc(Scan.created_at)).limit(5)
    recent_result = await session.execute(recent_query)
    recent = [
        {
            "scan_id": s.scan_id,
            "location": s.location,
            "worst_severity": s.worst_severity,
            "worst_label": s.worst_label,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
        for s in recent_result.scalars().all()
    ]

    return {
        "total_scans": total_scans,
        "severity_distribution": severity_dist,
        "disease_distribution": disease_dist,
        "location_distribution": location_dist,
        "average_confidence": avg_confidence,
        "recent_scans": recent,
    }
