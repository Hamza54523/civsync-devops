"""
LAYER 3 — evidence photo checks (FR-07 evidence, NFR security).

The file is OPENED with Pillow to prove it really is an image (the file name and the
browser's content type can be faked). Then it is re-saved, which:
- removes hidden metadata such as the phone's GPS position and camera details (privacy);
- removes anything hidden after the image data.
"""
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

from core.exceptions import ServiceError
from reports.domain import ALLOWED_IMAGE_FORMATS, MAX_PHOTO_BYTES, MAX_PHOTOS

Image.MAX_IMAGE_PIXELS = 40_000_000   # refuse "decompression bomb" images (about 40 megapixels)
MAX_SIDE = 2000                       # large photos are scaled down to this many pixels on the longest side
EXTENSIONS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


def clean_photos(files) -> list[tuple[bytes, str, str]]:
    """Return (content, extension, content_type) for each valid photo, or raise ServiceError."""
    files = list(files or [])
    if len(files) > MAX_PHOTOS:
        raise ServiceError(f"You can attach at most {MAX_PHOTOS} photos.", field="photos")
    return [_clean_one(f) for f in files]


def _clean_one(upload) -> tuple[bytes, str, str]:
    name = getattr(upload, "name", "photo")
    if upload.size > MAX_PHOTO_BYTES:
        raise ServiceError(f"{name} is larger than 5 MB.", field="photos", code="too_large")
    try:
        with Image.open(upload) as probe:
            probe.verify()                       # checks the file structure
        upload.seek(0)
        with Image.open(upload) as img:
            fmt = img.format
            if fmt not in ALLOWED_IMAGE_FORMATS:
                raise ServiceError(f"{name} is not a JPEG, PNG or WebP image.", field="photos", code="bad_type")
            img = ImageOps.exif_transpose(img)   # keep the photo the right way up
            img.thumbnail((MAX_SIDE, MAX_SIDE))
            if fmt == "JPEG" and img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            out = BytesIO()
            img.save(out, format=fmt, **({"quality": 85} if fmt in ("JPEG", "WEBP") else {}))   # no EXIF passed on
    except ServiceError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError, ValueError):
        raise ServiceError(f"{name} is not a valid image.", field="photos", code="bad_image")
    return out.getvalue(), EXTENSIONS[fmt], ALLOWED_IMAGE_FORMATS[fmt]
