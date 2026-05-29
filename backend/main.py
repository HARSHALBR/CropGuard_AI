"""
CropGuard AI — FastAPI Application Entry Point
"""

import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from api.routes import router


# ---------------------------------------------------------------------------
# Ensure data directories exist
# ---------------------------------------------------------------------------
DATA_DIRS = [
    settings.UPLOAD_DIR,
    settings.OUTPUT_DIR,
    settings.RESULTS_DIR,
    "./data/reports",
    "./data/samples",
]

for d in DATA_DIRS:
    Path(d).mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Application lifespan — run startup / shutdown logic
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB, load model, verify weather API. Shutdown: cleanup."""
    print("[CropGuard AI] Starting up...")
    print(f"   Upload dir:  {settings.UPLOAD_DIR}")
    print(f"   Output dir:  {settings.OUTPUT_DIR}")
    print(f"   Database:    {settings.DATABASE_URL}")
    print(f"   Weather API: {'configured' if settings.WEATHER_API_KEY != 'demo_key_replace_me' else 'demo mode'}")

    # Initialize database tables
    from database import init_db
    await init_db()

    print("[CropGuard AI] Ready!")
    yield
    print("[CropGuard AI] Shutting down.")


# ---------------------------------------------------------------------------
# Create FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="CropGuard AI",
    description="AI-Powered Crop Disease Detection & Weather-Based Forecasting",
    version="1.0.0",
    lifespan=lifespan,
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Static file serving for processed images ---
app.mount("/static/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
app.mount("/static/outputs", StaticFiles(directory=settings.OUTPUT_DIR), name="outputs")

# --- API Router ---
app.include_router(router, prefix="/api")


# ---------------------------------------------------------------------------
# Run with: uvicorn main:app --reload --port 8000
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
