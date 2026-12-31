
import os
from pathlib import Path
from uuid import uuid4
from io import BytesIO
from PIL import Image, ImageOps

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 20000000

def save_image(contents: bytes):
    if len(contents) > MAX_FILE_SIZE:
        raise ValueError("Image exceeds 10 MB limit")

    try:
        with Image.open(BytesIO(contents)) as image:
            if image.format not in ("JPEG", "PNG", "WEBP"):
                raise ValueError("Unsupported image format")

            # A diagnosis must describe one unambiguous photograph.
            if getattr(image, "is_animated", False):
                raise ValueError("Multiple frames")

            if image.width * image.height > 20000000:
                raise ValueError("Image resolution too large")

            image = ImageOps.exif_transpose(image)
            image = image.convert("RGB")
            image.thumbnail((1600, 1600))

    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("Invalid or unsupported image") from error

    # Keep storage failures separate from invalid input. Never unlink a
    # pre-existing file if exclusive creation failed.
    image.info.clear()
    path = UPLOAD_DIR / f"{uuid4().hex}.jpg"
    write_private_jpeg(image, path, quality=95)
    return path.name


def write_private_jpeg(image, path, *, quality=75):
    """Share exclusive, private creation across photos and derived overlays."""
    output = open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600))
    try:
        with output:
            image.save(output, format="JPEG", quality=quality)
    except Exception:
        path.unlink(missing_ok=True)
        raise
