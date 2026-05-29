"""
CropGuard AI — SQLAlchemy ORM Models
Defines the database schema for scan history, results, weather, and risk snapshots.
"""

import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON,
)
from sqlalchemy.orm import relationship

from database import Base


# ---------------------------------------------------------------------------
# Scan — Top-level record for each analysis run
# ---------------------------------------------------------------------------
class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(String(36), unique=True, nullable=False, index=True)
    location = Column(String(255), nullable=False, index=True)
    crop_type = Column(String(100), default="rice")
    status = Column(String(20), default="complete")
    processing_time_ms = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Aggregated fields for quick listing
    worst_label = Column(String(50), default="Healthy")
    worst_disease_type = Column(String(100), nullable=True)
    worst_severity = Column(String(20), default="Healthy")
    worst_confidence = Column(Float, default=0.0)

    # Relationships
    results = relationship("ScanResult", back_populates="scan", cascade="all, delete-orphan")
    weather = relationship("WeatherSnapshot", back_populates="scan", uselist=False, cascade="all, delete-orphan")
    risk = relationship("RiskSnapshot", back_populates="scan", uselist=False, cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# ScanResult — Per-image detection results
# ---------------------------------------------------------------------------
class ScanResult(Base):
    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(String(36), ForeignKey("scans.scan_id", ondelete="CASCADE"), nullable=False)
    image_id = Column(String(10), nullable=False)
    original_filename = Column(String(255), default="")
    label = Column(String(50), nullable=False)
    disease_type = Column(String(100), nullable=True)
    confidence = Column(Float, default=0.0)
    severity = Column(String(20), default="Healthy")
    infection_ratio = Column(Float, default=0.0)
    infected_zones = Column(Integer, default=1)
    original_url = Column(String(512), default="")
    heatmap_url = Column(String(512), default="")
    annotated_url = Column(String(512), default="")

    scan = relationship("Scan", back_populates="results")


# ---------------------------------------------------------------------------
# WeatherSnapshot — Weather conditions at time of scan
# ---------------------------------------------------------------------------
class WeatherSnapshot(Base):
    __tablename__ = "weather_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(String(36), ForeignKey("scans.scan_id", ondelete="CASCADE"), nullable=False, unique=True)
    location = Column(String(255), default="")
    temperature = Column(Float, default=0.0)
    humidity = Column(Integer, default=0)
    precipitation = Column(Float, default=0.0)
    wind_speed = Column(Float, default=0.0)
    description = Column(String(100), default="")
    is_fallback = Column(Integer, default=0)  # SQLite has no bool
    forecast_json = Column(JSON, nullable=True)

    scan = relationship("Scan", back_populates="weather")


# ---------------------------------------------------------------------------
# RiskSnapshot — Risk assessment at time of scan
# ---------------------------------------------------------------------------
class RiskSnapshot(Base):
    __tablename__ = "risk_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(String(36), ForeignKey("scans.scan_id", ondelete="CASCADE"), nullable=False, unique=True)
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String(20), default="Low")
    risk_level_next_day = Column(String(20), default="Low")
    trend = Column(String(20), default="Stable")
    rationale = Column(Text, default="")
    contributing_factors_json = Column(JSON, nullable=True)

    scan = relationship("Scan", back_populates="risk")
