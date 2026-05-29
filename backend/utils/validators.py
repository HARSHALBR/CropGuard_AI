"""
CropGuard AI — File Validators
Server-side validation utilities for uploaded files.
"""

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

# Magic byte signatures for file type verification
MAGIC_SIGNATURES = {
    b"\xff\xd8\xff": "JPEG",
    b"\x89PNG\r\n\x1a\n": "PNG",
    b"\x89PNG": "PNG",
}


def validate_file_extension(filename: str) -> tuple[bool, str]:
    """Check if file extension is allowed."""
    if "." not in filename:
        return False, "File has no extension."

    ext = "." + filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported format: {ext}. Please use JPG, JPEG, or PNG."

    return True, "OK"


def validate_magic_bytes(content: bytes) -> tuple[bool, str]:
    """Verify file content matches expected image format via magic bytes."""
    if len(content) < 8:
        return False, "File is too small to be a valid image."

    for magic, fmt in MAGIC_SIGNATURES.items():
        if content[:len(magic)] == magic:
            return True, fmt

    return False, "File content does not match a supported image format."


def validate_file_size(content: bytes, max_size_bytes: int) -> tuple[bool, str]:
    """Check that file size is within limits."""
    if len(content) == 0:
        return False, "File is empty."

    if len(content) > max_size_bytes:
        max_mb = max_size_bytes / (1024 * 1024)
        return False, f"File exceeds the {max_mb:.0f} MB size limit."

    return True, "OK"
