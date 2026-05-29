"""
CropGuard AI — Image Preprocessor
Validates, resizes, normalizes, and prepares images for the AI model.
"""

import io
import numpy as np
from PIL import Image, ImageFilter, ExifTags
from fastapi import UploadFile

from config import settings


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAGIC_BYTES = {
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG": "png",
}


async def validate_image(upload_file: UploadFile) -> dict:
    """
    Validate an uploaded image file.
    Returns dict with 'valid', 'message', 'code' keys.
    """
    filename = upload_file.filename or ""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    # Check extension
    if ext not in ALLOWED_EXTENSIONS:
        return {
            "valid": False,
            "message": f"Unsupported format: {ext}. Please upload JPG, JPEG, or PNG images.",
            "code": "INVALID_FORMAT",
        }

    # Check file size
    content = await upload_file.read()
    await upload_file.seek(0)  # Reset for later reading

    if len(content) == 0:
        return {
            "valid": False,
            "message": "The uploaded file is empty. Please select a valid image.",
            "code": "EMPTY_FILE",
        }

    if len(content) > settings.max_file_size_bytes:
        return {
            "valid": False,
            "message": f"File size exceeds the {settings.MAX_FILE_SIZE_MB} MB limit.",
            "code": "FILE_TOO_LARGE",
        }

    # Check magic bytes
    header = content[:4]
    is_valid_magic = any(header.startswith(magic) for magic in MAGIC_BYTES)
    if not is_valid_magic:
        return {
            "valid": False,
            "message": "File does not appear to be a valid image. Please upload JPG or PNG.",
            "code": "INVALID_FORMAT",
        }

    # Try to open with Pillow
    try:
        img = Image.open(io.BytesIO(content))
        img.verify()
    except Exception:
        return {
            "valid": False,
            "message": "This image file appears to be damaged. Please try a different file.",
            "code": "CORRUPT_FILE",
        }

    return {"valid": True, "message": "OK", "code": "OK"}


# ---------------------------------------------------------------------------
# EXIF Orientation Correction
# ---------------------------------------------------------------------------
def correct_orientation(image: Image.Image) -> Image.Image:
    """Auto-correct image rotation using EXIF data."""
    try:
        exif = image._getexif()
        if exif is None:
            return image

        orientation_key = None
        for key, val in ExifTags.TAGS.items():
            if val == "Orientation":
                orientation_key = key
                break

        if orientation_key and orientation_key in exif:
            orientation = exif[orientation_key]
            rotations = {3: 180, 6: 270, 8: 90}
            if orientation in rotations:
                image = image.rotate(rotations[orientation], expand=True)
    except (AttributeError, KeyError):
        pass

    return image


# ---------------------------------------------------------------------------
# Preprocessing Pipeline
# ---------------------------------------------------------------------------
def preprocess_image(
    image_path: str,
    target_size: int = 224,
    apply_clahe: bool = False,
) -> tuple[np.ndarray, Image.Image]:
    """
    Full preprocessing pipeline:
      1. Load image
      2. Correct orientation
      3. Convert to RGB
      4. Resize with letterboxing
      5. Normalize
      6. Return as numpy array + original PIL image

    Returns:
        (preprocessed_array, original_pil_image)
    """
    # Load
    image = Image.open(image_path)
    image = correct_orientation(image)

    # Convert to RGB
    if image.mode != "RGB":
        image = image.convert("RGB")

    original = image.copy()

    # Resize with aspect ratio preservation (letterbox)
    img_resized = letterbox_resize(image, target_size)

    # Convert to numpy array
    img_array = np.array(img_resized, dtype=np.float32) / 255.0

    # ImageNet normalization
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    img_array = (img_array - mean) / std

    return img_array, original


def letterbox_resize(image: Image.Image, target_size: int) -> Image.Image:
    """Resize image preserving aspect ratio with padding."""
    w, h = image.size
    scale = min(target_size / w, target_size / h)
    new_w, new_h = int(w * scale), int(h * scale)

    image = image.resize((new_w, new_h), Image.LANCZOS)

    # Create canvas with padding
    canvas = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    paste_x = (target_size - new_w) // 2
    paste_y = (target_size - new_h) // 2
    canvas.paste(image, (paste_x, paste_y))

    return canvas
