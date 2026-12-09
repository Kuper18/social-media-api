from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser

from user_profile.models import Profile


def create_user(email: str, is_verified=True) -> AbstractUser:
    return get_user_model().objects.create_user(
        first_name="Test",
        last_name="Test",
        email=email,
        password="Password!",
        is_verified=is_verified,
    )


def make_profile(user: AbstractUser, nickname: str, **extra) -> Profile:
    return Profile.objects.create(user=user, nickname=nickname, **extra)
