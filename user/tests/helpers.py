from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from shared.factories import create_user
from user.models import EmailConfirmationToken

PASSWORD = "strongpass123"
REGISTER_URL = reverse("user:create-user")
ME_URL = reverse("user:manage-user")
User = get_user_model()


def make_user(email="test@example.com", is_verified=False):
    return create_user(email=email, is_verified=is_verified, password=PASSWORD)


def age_token(token, delta):
    EmailConfirmationToken.objects.filter(pk=token.pk).update(
        created_at=timezone.now() - delta
    )
    token.refresh_from_db()
