import os
import uuid

from django.utils.text import slugify


def generate_post_image_path(instance, filename: str) -> str:
    _, extension = os.path.splitext(filename)

    return f"posts/{slugify(instance.title)}-{uuid.uuid4()}{extension}"
