from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from PIL import Image, UnidentifiedImageError


MAX_EVENT_IMAGE_BYTES = 5 * 1024 * 1024
MAX_EVENT_IMAGE_PIXELS = 40_000_000
ALLOWED_EVENT_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
EVENT_IMAGE_FORMATS_BY_EXTENSION = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG",
    "webp": "WEBP",
}
event_image_extension_validator = FileExtensionValidator(
    allowed_extensions=("jpg", "jpeg", "png", "webp"),
    message="Usá una imagen JPG, PNG o WebP.",
)


def validate_event_image(upload):
    if upload.size > MAX_EVENT_IMAGE_BYTES:
        raise ValidationError("La imagen no puede superar los 5 MB.")

    extension = Path(upload.name or "").suffix.lower().lstrip(".")
    if extension not in EVENT_IMAGE_FORMATS_BY_EXTENSION:
        raise ValidationError("Usá una imagen JPG, PNG o WebP.")

    try:
        upload.seek(0)
        with Image.open(upload) as image:
            if (
                image.format not in ALLOWED_EVENT_IMAGE_FORMATS
                or image.format != EVENT_IMAGE_FORMATS_BY_EXTENSION[extension]
            ):
                raise ValidationError("El contenido del archivo no es una imagen permitida.")
            if image.width * image.height > MAX_EVENT_IMAGE_PIXELS:
                raise ValidationError("La imagen excede las dimensiones permitidas.")
            image.verify()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValidationError("No se pudo validar la imagen.") from error
    finally:
        upload.seek(0)
