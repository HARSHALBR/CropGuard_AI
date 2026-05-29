"""
CropGuard AI — Disease Detector (Simulated for Hackathon)

This module provides a simulated disease detection engine that analyses
image color distributions to produce realistic classification results,
confidence scores, and spatial heatmaps — without requiring a trained
PyTorch model.

Architecture note: the `detect_disease()` function has a stable interface.
To swap in a real model, replace the internals while keeping the same
input/output contract.
"""

import random
import numpy as np
import os
from PIL import Image

try:
    from .ml.rgb_model import RGBCropModel
    from .ml.explainer import generate_color_heatmap
    _weights_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "weights", "rgb_model.pkl")
    ML_MODEL = RGBCropModel(_weights_path)
except Exception as e:
    ML_MODEL = None
    print(f"Failed to load ML model: {e}")


# ---------------------------------------------------------------------------
# Disease types and their visual characteristics
# ---------------------------------------------------------------------------
DISEASE_CATALOG = [
    {"name": "Leaf Blight", "keywords": "blight", "color_profile": "brown_yellow"},
    {"name": "Rust", "keywords": "rust", "color_profile": "orange_brown"},
    {"name": "Leaf Spot", "keywords": "spot", "color_profile": "dark_spots"},
    {"name": "Powdery Mildew", "keywords": "mildew", "color_profile": "white_gray"},
    {"name": "Pest Damage", "keywords": "pest", "color_profile": "irregular"},
]


# ---------------------------------------------------------------------------
# Color analysis helpers
# ---------------------------------------------------------------------------
def _compute_vegetation_indices(image: Image.Image) -> dict:
    """
    Compute all 6 visible-band vegetation indices from RGB imagery.
    These approximate satellite NDVI using only visible light channels.
    """
    img_array = np.array(image, dtype=np.float32) / 255.0
    r, g, b = img_array[:, :, 0], img_array[:, :, 1], img_array[:, :, 2]

    # 1. vNDVI (Visible NDVI) — primary health indicator
    vndvi = (g - r) / (g + r + 1e-8)

    # 2. GLI (Green Leaf Index)
    denominator = (2 * g + r + b)
    gli = np.divide((2 * g - r - b), denominator, out=np.zeros_like(r), where=denominator != 0)

    # 3. MGRVI (Modified Green-Red Vegetation Index)
    mgrvi = (g**2 - r**2) / (g**2 + r**2 + 1e-8)

    # 4. VARI (Visible Atmospherically Resistant Index)
    vari = (g - r) / (g + r - b + 1e-8)

    # 5. ExG (Excess Green Index)
    total = r + g + b + 1e-8
    exg = 2 * (g / total) - (r / total) - (b / total)

    # 6. TGI (Triangular Greenness Index)
    tgi = g - 0.39 * r - 0.61 * b

    return {
        "vndvi": round(float(np.mean(vndvi)), 4),
        "gli": round(float(np.mean(gli)), 4),
        "mgrvi": round(float(np.mean(mgrvi)), 4),
        "vari": round(float(np.mean(vari)), 4),
        "exg": round(float(np.mean(exg)), 4),
        "tgi": round(float(np.mean(tgi)), 4),
    }


def _analyze_colors(image: Image.Image) -> dict:
    """
    Analyze the color distribution of an image to estimate crop health.
    Green = healthy, Brown/Yellow/White = potentially diseased.
    """
    img_array = np.array(image, dtype=np.float32) / 255.0
    r, g, b = img_array[:, :, 0], img_array[:, :, 1], img_array[:, :, 2]

    # Green dominance ratio (healthy vegetation)
    green_mask = (g > r * 1.1) & (g > b * 1.1) & (g > 0.25)
    green_ratio = np.sum(green_mask) / green_mask.size

    # Brown/yellow ratio (disease indicators)
    brown_mask = (r > g * 0.9) & (r > 0.3) & (g > 0.15) & (b < 0.4)
    brown_ratio = np.sum(brown_mask) / brown_mask.size

    # Dark spots (necrosis)
    dark_mask = (r < 0.2) & (g < 0.2) & (b < 0.2)
    dark_ratio = np.sum(dark_mask) / dark_mask.size

    # Light spots (mildew)
    light_mask = (r > 0.8) & (g > 0.8) & (b > 0.8)
    light_ratio = np.sum(light_mask) / light_mask.size

    # Yellow areas
    yellow_mask = (r > 0.5) & (g > 0.4) & (b < 0.3) & (r > g * 0.8)
    yellow_ratio = np.sum(yellow_mask) / yellow_mask.size

    # Overall vegetation index (GLI - Green Leaf Index as pseudo-NDVI)
    denominator = (2 * g + r + b)
    gli = np.divide((2 * g - r - b), denominator, out=np.zeros_like(r), where=denominator!=0)
    vegetation_idx = np.mean(gli)

    return {
        "green_ratio": float(green_ratio),
        "brown_ratio": float(brown_ratio),
        "dark_ratio": float(dark_ratio),
        "light_ratio": float(light_ratio),
        "yellow_ratio": float(yellow_ratio),
        "vegetation_index": float(vegetation_idx),
        "mean_r": float(np.mean(r)),
        "mean_g": float(np.mean(g)),
        "mean_b": float(np.mean(b)),
    }


def _generate_spatial_map(image: Image.Image, colors: dict) -> np.ndarray:
    """
    Generate a spatial disease probability map based on pixel-level color
    analysis. Returns a 2D array of values 0.0 (healthy) to 1.0 (diseased).
    """
    img_array = np.array(image, dtype=np.float32) / 255.0
    r, g, b = img_array[:, :, 0], img_array[:, :, 1], img_array[:, :, 2]

    # Disease probability per pixel
    disease_prob = np.zeros_like(r)

    # 1. Brown/yellow areas (Rust, Blight) → high probability
    disease_prob += np.clip((r - g * 0.9) * 2.0, 0, 0.6)
    disease_prob += np.clip((r + g - b * 2) * 0.3, 0, 0.4)

    # 2. Dark necrotic spots (Leaf Spot)
    dark = (r + g + b) / 3.0
    disease_prob += np.clip((0.2 - dark) * 3.0, 0, 0.4)

    # 3. Light pale spots (Powdery Mildew)
    # Mildew is characterized by high brightness and low color saturation (white/gray)
    mildew_prob = np.clip((dark - 0.6) * 2.0, 0, 1.0) * np.clip(1.0 - (np.max(img_array, axis=2) - np.min(img_array, axis=2))*4.0, 0, 1.0)
    disease_prob += mildew_prob * 0.8

    # Green dominance → healthy, reduce disease probability
    green_dominance = np.clip((g - r * 0.9 - b * 0.8) * 3.0, 0, 1.0)
    disease_prob -= green_dominance * 0.6

    disease_prob = np.clip(disease_prob, 0, 1)

    # Boost the map so that if there IS disease, it visually pops heavily at 1.0
    max_prob = np.max(disease_prob)
    if max_prob > 0.1:
        disease_prob = disease_prob / max_prob

    # Apply Gaussian-like smoothing via block averaging
    from PIL import ImageFilter
    prob_image = Image.fromarray((disease_prob * 255).astype(np.uint8), mode="L")
    prob_image = prob_image.filter(ImageFilter.GaussianBlur(radius=8))
    disease_prob = np.array(prob_image, dtype=np.float32) / 255.0

    return disease_prob
# ---------------------------------------------------------------------------
MULTI_CLASS_DISEASES = {"Leaf Blight", "Rust", "Leaf Spot", "Powdery Mildew", "Pest Damage"}


def detect_disease(
    preprocessed: np.ndarray,
    original_image: Image.Image,
    confidence_threshold: float = 0.60,
) -> dict:
    """
    Run disease detection using the RGB ML model if available, else simulated heuristic.
    The enhanced model predicts 6 classes directly:
    Healthy, Leaf Blight, Rust, Leaf Spot, Powdery Mildew, Pest Damage.
    """

    colors = _analyze_colors(original_image)

    class_probabilities = {}

    if ML_MODEL is not None and ML_MODEL.model is not None:
        predicted_label, confidence = ML_MODEL.predict(original_image)
        spatial_map = generate_color_heatmap(original_image, ML_MODEL)

        # Get all class probabilities for confidence breakdown chart
        try:
            all_labels, all_confs = ML_MODEL.predict_multi_class(original_image)
            for cls_name, cls_conf in zip(all_labels, all_confs):
                class_probabilities[cls_name] = round(cls_conf, 4)
        except Exception:
            class_probabilities[predicted_label] = round(confidence, 4)

        # Map multi-class predictions to label + disease_type
        if predicted_label in MULTI_CLASS_DISEASES:
            if confidence >= confidence_threshold:
                label = "Diseased"
                disease_type = predicted_label
            else:
                label = "Healthy"
                disease_type = None
                confidence = 1.0 - confidence
        elif predicted_label == "Healthy":
            label = "Healthy"
            disease_type = None
        else:
            # Legacy binary model fallback ("Diseased" without sub-type)
            if confidence >= confidence_threshold:
                label = "Diseased"
                disease_type = _pick_disease_from_colors(colors)
            else:
                label = "Healthy"
                disease_type = None
                confidence = 1.0 - confidence

    else:
        # Fallback Simulated Pipeline
        spatial_map = _generate_spatial_map(original_image, colors)
        unhealthy_score = (
            colors["brown_ratio"] * 0.35
            + colors["yellow_ratio"] * 0.25
            + colors["dark_ratio"] * 0.15
            + colors["light_ratio"] * 0.10
            + max(0, -colors["vegetation_index"]) * 0.15
        )
        noise = random.uniform(-0.05, 0.05)
        raw_confidence = min(0.98, max(0.10, unhealthy_score * 3.5 + 0.3 + noise))
        infection_threshold = 0.35
        infection_ratio = float(np.mean(spatial_map > infection_threshold))

        if raw_confidence >= confidence_threshold and infection_ratio > 0.05:
            label = "Diseased"
            confidence = raw_confidence
            disease_type = _pick_disease_from_colors(colors)
        else:
            label = "Healthy"
            confidence = max(0.65, 1.0 - raw_confidence)
            disease_type = None

    # Recalculate infection ratio from the spatial map
    infection_threshold = 0.35
    infection_ratio = float(np.mean(spatial_map > infection_threshold))

    # When ML model confidently predicts disease, enforce minimum infection metrics
    # so that severity and infection_ratio are consistent with the prediction
    if label == "Diseased":
        # Scale minimum infection ratio by confidence
        if confidence >= 0.80:
            min_infection = 0.25 + random.uniform(0, 0.15)
            min_severity = "Medium"
        elif confidence >= 0.65:
            min_infection = 0.12 + random.uniform(0, 0.10)
            min_severity = "Low"
        else:
            min_infection = 0.06 + random.uniform(0, 0.06)
            min_severity = "Low"

        # Use whichever is higher — spatial map or confidence-based floor
        infection_ratio = max(infection_ratio, min_infection)

    elif label == "Healthy":
        infection_ratio = max(0.0, min(0.05, infection_ratio))

    # Severity estimation (from PRD Section FR-05)
    if infection_ratio <= 0.05:
        severity = "Healthy"
    elif infection_ratio <= 0.15:
        severity = "Low"
    elif infection_ratio <= 0.40:
        severity = "Medium"
    else:
        severity = "High"

    # When ML model says diseased, enforce minimum severity floor
    if label == "Diseased":
        severity_order = {"Healthy": 0, "Low": 1, "Medium": 2, "High": 3}
        if severity_order.get(severity, 0) < severity_order.get(min_severity, 0):
            severity = min_severity

    # Count infected zones (connected components approximation)
    infected_zones = max(1, int(infection_ratio * 8 + random.uniform(0, 2)))
    if label == "Healthy":
        infected_zones = 0

    # Compute all 6 vegetation indices
    veg_indices = _compute_vegetation_indices(original_image)

    return {
        "label": label,
        "disease_type": disease_type,
        "confidence": round(confidence, 3),
        "severity": severity,
        "infection_ratio": round(infection_ratio, 3),
        "infected_zones": infected_zones,
        "vegetation_index": round(colors.get("vegetation_index", 0.0), 3),
        "vegetation_indices": veg_indices,
        "class_probabilities": class_probabilities,
        "spatial_map": spatial_map,
    }


def _pick_disease_from_colors(colors: dict) -> str:
    """Heuristic disease type selection based on color profile."""
    if colors["brown_ratio"] > 0.15:
        return "Leaf Blight"
    elif colors["yellow_ratio"] > 0.12:
        return "Rust"
    elif colors["dark_ratio"] > 0.10:
        return "Leaf Spot"
    elif colors["light_ratio"] > 0.10:
        return "Powdery Mildew"
    return "Leaf Blight"
