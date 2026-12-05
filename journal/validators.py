from django.core.exceptions import ValidationError
from PIL import Image

MAX_IMAGE_MB = 5


def validate_image(file):
    if file.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f"Photo must be smaller than {MAX_IMAGE_MB} MB.")
    try:
        Image.open(file).verify()
    except Exception:
        raise ValidationError("That file isn't a valid image.")
    finally:
        file.seek(0)