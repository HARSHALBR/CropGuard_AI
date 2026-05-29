"""
CropGuard AI — Pydantic Schemas
Request/response models matching PRD Section 21 API contract.
"""

from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional


# ---------------------------------------------------------------------------
# Weather schemas
# ---------------------------------------------------------------------------
class ForecastDay(BaseModel):
    date: str
    temp_high: float
    temp_low: float
    humidity: int
    rain_probability: int
    wind_speed: float
    description: str


class CurrentWeather(BaseModel):
    temperature: float
    humidity: int
    precipitation: float
    wind_speed: float
    cloud_cover: int
    description: str
    icon: str = "partly_cloudy"


class WeatherResponse(BaseModel):
    location: str
    current: CurrentWeather
    forecast: list[ForecastDay]
    is_fallback: bool = False


# ---------------------------------------------------------------------------
# Detection schemas
# ---------------------------------------------------------------------------
class BoundingBox(BaseModel):
    x: int
    y: int
    w: int
    h: int
    confidence: float


class DetectionResult(BaseModel):
    label: str
    disease_type: Optional[str] = None
    confidence: float
    severity: str
    infection_ratio: float
    infected_zones: int = 1
    vegetation_index: float = 0.0
    vegetation_indices: dict = {}
    class_probabilities: dict = {}
    bounding_boxes: list[BoundingBox] = []


class Visualization(BaseModel):
    original_url: str
    heatmap_url: str
    annotated_url: str


class ImageResult(BaseModel):
    image_id: str
    original_filename: str
    detection: DetectionResult
    visualizations: Visualization


# ---------------------------------------------------------------------------
# Risk schemas
# ---------------------------------------------------------------------------
class ContributingFactor(BaseModel):
    factor: str
    value: str
    impact: str
    detail: str = ""


class DailyRiskForecast(BaseModel):
    """Per-day risk assessment for the 5-day forecast timeline."""
    date: str
    day_name: str
    risk_score: float
    risk_level: str
    instruction: str
    weather_summary: str
    temp_high: float = 0.0
    temp_low: float = 0.0
    humidity: int = 0
    rain_probability: int = 0


class RiskResponse(BaseModel):
    risk_score: float
    risk_level_current: str
    risk_level_next_day: str
    risk_trend_3day: str
    rationale: str
    contributing_factors: list[ContributingFactor]
    daily_forecast: list[DailyRiskForecast] = []


# ---------------------------------------------------------------------------
# Recommendation schemas
# ---------------------------------------------------------------------------
class Recommendation(BaseModel):
    priority: int
    urgency: str
    icon: str
    action: str
    detail: str


# ---------------------------------------------------------------------------
# Report schemas
# ---------------------------------------------------------------------------
class ReportResponse(BaseModel):
    summary_text: str
    scan_id: str


# ---------------------------------------------------------------------------
# Full analysis response
# ---------------------------------------------------------------------------
class AnalysisResponse(BaseModel):
    scan_id: str
    status: str = "complete"
    processing_time_ms: int
    location: str
    results: list[ImageResult]
    weather: Optional[WeatherResponse] = None
    risk: Optional[RiskResponse] = None
    recommendations: list[Recommendation] = []
    report: Optional[ReportResponse] = None


# ---------------------------------------------------------------------------
# Error response
# ---------------------------------------------------------------------------
class ErrorResponse(BaseModel):
    error: str
    code: str


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
class HealthResponse(BaseModel):
    status: str = "healthy"
    model_loaded: bool = True
    weather_api: str = "connected"
    database: str = "connected"
    version: str = "1.0.0"


# ---------------------------------------------------------------------------
# History schemas
# ---------------------------------------------------------------------------
class ScanHistoryItem(BaseModel):
    scan_id: str
    location: str
    crop_type: str = "rice"
    status: str = "complete"
    processing_time_ms: int = 0
    created_at: Optional[str] = None
    worst_label: str = "Healthy"
    worst_disease_type: Optional[str] = None
    worst_severity: str = "Healthy"
    worst_confidence: float = 0.0


class ScanHistoryResponse(BaseModel):
    items: list[ScanHistoryItem]
    total: int
    page: int
    limit: int
    pages: int


# ---------------------------------------------------------------------------
# Analytics schemas
# ---------------------------------------------------------------------------
class AnalyticsResponse(BaseModel):
    total_scans: int = 0
    severity_distribution: dict = {}
    disease_distribution: dict = {}
    location_distribution: dict = {}
    average_confidence: float = 0.0
    recent_scans: list[dict] = []
