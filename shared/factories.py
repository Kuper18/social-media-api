import io

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image


def create_user(
    email: str,
    is_verified=True,
    password="Password!",
) -> AbstractUser:
    """
    this function is used only for testing purposes
    """
    return get_user_model().objects.create_user(
        first_name="Test",
        last_name="Test",
        email=email,
        password=password,
        is_verified=is_verified,
    )


def make_image(name: str = "image.png") -> SimpleUploadedFile:
    buffer = io.BytesIO()
    Image.new("RGB", (50, 50), color="red").save(buffer, format="PNG")
    return SimpleUploadedFile(
        name, buffer.getvalue(), content_type="image/png"
    )
