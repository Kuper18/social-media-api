from django.contrib.auth.models import AbstractUser

from user_profile.models import Profile


def make_profile(user: AbstractUser, nickname: str, **extra) -> Profile:
    return Profile.objects.create(user=user, nickname=nickname, **extra)
