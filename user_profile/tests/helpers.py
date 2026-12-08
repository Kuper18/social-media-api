from django.contrib.auth import get_user_model

from user_profile.models import Profile


def create_user(email, is_verified=True):
    return get_user_model().objects.create_user(
        first_name="Test",
        last_name="Test",
        email=email,
        password="Password!",
        is_verified=is_verified,
    )


def make_profile(user, nickname, **extra):
    return Profile.objects.create(user=user, nickname=nickname, **extra)
