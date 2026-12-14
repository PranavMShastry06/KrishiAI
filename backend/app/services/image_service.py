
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

            if image.width * image.height > 20000000:
                raise ValueError("Image resolution too large")

            image = ImageOps.exif_transpose(image)
            image = image.convert("RGB")
            image.thumbnail((1600, 1600))

            filename = f"{uuid4().hex}.jpg"
            path = UPLOAD_DIR / filename

            image.save(path, format="JPEG", quality=95)

        return filename

    except Exception as error:
        raise ValueError("Invalid or unsupported image") from error