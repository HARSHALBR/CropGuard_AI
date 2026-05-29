"""
CropGuard AI — NDVI-Style Heatmap Generator
Creates color-coded vegetation health overlays similar to satellite NDVI imagery.
Green = Healthy vegetation, Yellow = Moderate stress, Red = Diseased/Severe stress.
Bare soil and non-vegetation areas are shown in neutral tones — NOT as disease.
"""

import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cv2


# ---------------------------------------------------------------------------
# NDVI-style color gradient: Red → Orange → Yellow → Light Green → Dark Green
# ---------------------------------------------------------------------------
def _ndvi_colormap(n=256):
    """
    Build an NDVI-style colormap (256 entries).
    Index 0 = most diseased/stressed (red)
    Index 255 = healthiest (dark green)
    """
    cmap = np.zeros((n, 3), dtype=np.uint8)

    for i in range(n):
        t = i / (n - 1)  # 0.0 (stressed) → 1.0 (healthy)

        if t < 0.15:
            # Deep red (severe disease)
            s = t / 0.15
            r, g, b = 180 + int(40 * s), int(20 * s), 0
        elif t < 0.30:
            # Red to orange
            s = (t - 0.15) / 0.15
            r, g, b = 220 + int(35 * s), 20 + int(100 * s), 0
        elif t < 0.45:
            # Orange to yellow
            s = (t - 0.30) / 0.15
            r, g, b = 255, 120 + int(115 * s), 0
        elif t < 0.60:
            # Yellow to yellow-green
            s = (t - 0.45) / 0.15
            r, g, b = 255 - int(80 * s), 235 - int(15 * s), int(20 * s)
        elif t < 0.75:
            # Yellow-green to green
            s = (t - 0.60) / 0.15
            r, g, b = 175 - int(90 * s), 220 - int(30 * s), 20 + int(30 * s)
        elif t < 0.90:
            # Green to rich green
            s = (t - 0.75) / 0.15
            r, g, b = 85 - int(40 * s), 190 - int(20 * s), 50 + int(15 * s)
        else:
            # Rich green to deep green
            s = (t - 0.90) / 0.10
            r, g, b = 45 - int(15 * s), 170 - int(30 * s), 65 + int(10 * s)

        cmap[i] = [
            max(0, min(255, r)),
            max(0, min(255, g)),
            max(0, min(255, b)),
        ]

    return cmap


# Neutral color for non-vegetation (soil, roads, structures)
SOIL_COLOR = np.array([160, 140, 110], dtype=np.uint8)  # Muted brown

NDVI_CMAP = _ndvi_colormap(256)


def _compute_vegetation_mask(image: Image.Image) -> np.ndarray:
    """
    Detect which pixels are actual vegetation vs soil/bare ground.
    Returns a float mask: 1.0 = vegetation, 0.0 = non-vegetation.

    Uses multiple cues to catch healthy green AND dry/yellow/brown crops,
    while excluding dark bare soil, deep shadows, and blue/gray artifacts.
    """
    img = np.array(image, dtype=np.float32) / 255.0
    r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]

    # Brightness — exclude deep shadows and dark soil
    brightness = (r + g + b) / 3.0
    
    # Saturation — plants (even dry/yellow) usually have higher color saturation than dirt/soil
    cmax = np.max(img, axis=2)
    cmin = np.min(img, axis=2)
    saturation = cmax - cmin
    
    # Yellow/Green/Brown dominance over blue (plant matter usually has low blue)
    rg_vs_b = ((r + g) / 2.0) - b

    # Create a score that detects BOTH healthy green plants AND dry/yellow/brown stressed plants
    veg_score = np.zeros_like(r)
    
    # Brightness factor: soil is usually darker. We penalize very dark pixels.
    veg_score += np.clip((brightness - 0.15) * 4.0, 0, 1) * 0.4
    
    # Saturation factor: soil is often grayish/low saturation.
    veg_score += np.clip((saturation - 0.05) * 4.0, 0, 1) * 0.3
    
    # RG dominance factor: validates it's in the green/yellow/red spectrum, not blue/gray
    veg_score += np.clip(rg_vs_b * 4.0, 0, 1) * 0.3

    # Threshold: above 0.35 is vegetation
    veg_mask = np.clip((veg_score - 0.35) * 4.0, 0, 1)

    # Smooth the mask to avoid harsh edges
    veg_mask = cv2.GaussianBlur(veg_mask.astype(np.float32), (15, 15), 4)

    return veg_mask


def _compute_health_map(image: Image.Image) -> np.ndarray:
    """
    Compute a pixel-level vegetation health map from RGB imagery.
    Combines multiple vegetation indices for a robust health score.
    Returns values 0.0 (severe stress/disease) to 1.0 (healthy).
    """
    img = np.array(image, dtype=np.float32) / 255.0
    r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]

    # vNDVI — primary green-red ratio
    vndvi = (g - r) / (g + r + 1e-8)

    # GLI — green leaf index
    denom = 2 * g + r + b + 1e-8
    gli = (2 * g - r - b) / denom

    # ExG — excess green
    total = r + g + b + 1e-8
    exg = 2 * (g / total) - (r / total) - (b / total)

    # Combine indices (weighted average)
    health = 0.45 * vndvi + 0.30 * gli + 0.25 * exg

    # Normalize to 0-1 range (typical range: -0.3 to +0.5)
    health = (health + 0.3) / 0.8
    health = np.clip(health, 0.0, 1.0)

    return health


def _apply_ndvi_colormap_with_mask(
    health_map: np.ndarray,
    veg_mask: np.ndarray,
    original_image: Image.Image,
) -> np.ndarray:
    """
    Apply NDVI color ramp to vegetation pixels only.
    Non-vegetation (soil) pixels show a muted version of the original image.
    """
    h, w = health_map.shape

    # NDVI colors for vegetation
    indices = np.clip((health_map * 255).astype(np.int32), 0, 255)
    veg_colored = NDVI_CMAP[indices]  # Shape: (h, w, 3)

    # For soil/non-vegetation: show desaturated original
    orig = np.array(original_image.resize((w, h)), dtype=np.float32)
    gray = np.mean(orig, axis=2, keepdims=True)
    # Slight brownish tint for soil
    soil_tinted = np.stack([
        np.clip(gray[:, :, 0] * 0.85 + 30, 0, 255),
        np.clip(gray[:, :, 0] * 0.75 + 20, 0, 255),
        np.clip(gray[:, :, 0] * 0.55 + 15, 0, 255),
    ], axis=-1).astype(np.uint8)

    # Blend: vegetation gets NDVI colors, soil gets neutral tint
    mask_3d = veg_mask[:, :, np.newaxis]
    result = (veg_colored.astype(np.float32) * mask_3d +
              soil_tinted.astype(np.float32) * (1 - mask_3d))

    return result.clip(0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# Main heatmap generation
# ---------------------------------------------------------------------------
def generate_heatmap_overlay(
    image_path: str,
    original_image: Image.Image,
    detection: dict,
    image_id: str,
    output_dir: str,
    overlay_opacity: float = 0.55,
) -> tuple[str, str]:
    """
    Generate NDVI-style heatmap and annotated overlays.
    Distinguishes vegetation (green→red health) from bare soil (neutral).

    Returns:
        (heatmap_path, annotated_path)
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    w, h = original_image.size

    # --- Compute vegetation mask (soil vs. vegetation) ---
    veg_mask = _compute_vegetation_mask(original_image)

    # --- Compute vegetation health map ---
    health_map = _compute_health_map(original_image)

    # Incorporate ML spatial map if available (boost disease regions in vegetation)
    spatial_map = detection.get("spatial_map")
    if spatial_map is not None:
        sp_resized = cv2.resize(spatial_map, (w, h))
        sp_resized = np.clip(sp_resized, 0, 1)

        # Directly subtract disease probability from health to force infected areas to 0.0 (Deep Red)
        disease_effect = sp_resized * veg_mask * 1.5
        health_map = health_map - disease_effect
        health_map = np.clip(health_map, 0, 1)

    # Smooth for natural satellite-like appearance
    health_map_smooth = cv2.GaussianBlur(health_map, (11, 11), 4)
    veg_mask_smooth = cv2.GaussianBlur(veg_mask, (11, 11), 4)

    # --- Apply NDVI colormap (vegetation only) ---
    heatmap_rgb = _apply_ndvi_colormap_with_mask(
        health_map_smooth, veg_mask_smooth, original_image
    )
    heatmap_image = Image.fromarray(heatmap_rgb)

    # Save pure heatmap
    heatmap_path = str(Path(output_dir) / f"{image_id}_heatmap.png")
    heatmap_image.save(heatmap_path)

    # --- Generate annotated image (overlay on original) ---
    annotated = original_image.copy().convert("RGBA")
    heatmap_rgba = heatmap_image.convert("RGBA")

    # Apply opacity
    alpha = int(overlay_opacity * 255)
    heatmap_rgba.putalpha(alpha)

    # Composite
    annotated = Image.alpha_composite(annotated, heatmap_rgba)
    annotated_rgb = annotated.convert("RGB")

    # --- Draw explicit contours around infected areas ---
    if detection.get("label") == "Diseased" and spatial_map is not None:
        infected_mask = (sp_resized > 0.4) & (veg_mask > 0.2)
        binary_mask = (infected_mask * 255).astype(np.uint8)
        
        contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        valid_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > 100]
        
        if valid_contours:
            annotated_cv = np.array(annotated.convert("RGBA"))
            # Create a transparent overlay layer
            overlay = annotated_cv.copy()
            
            # Fill the infected zones with a semi-transparent red/magenta tint
            cv2.fillPoly(overlay, valid_contours, (255, 0, 0, 150))
            
            # Draw bright Cyan/White boundaries
            cv2.drawContours(overlay, valid_contours, -1, (0, 255, 255, 255), 3)
            
            # Blend the overlay back into the annotated image
            cv2.addWeighted(overlay, 0.7, annotated_cv, 0.3, 0, annotated_cv)
            annotated_rgb = Image.fromarray(annotated_cv).convert("RGB")

    # Save annotated image
    annotated_path = str(Path(output_dir) / f"{image_id}_annotated.png")
    annotated_rgb.save(annotated_path)

    return heatmap_path, annotated_path
