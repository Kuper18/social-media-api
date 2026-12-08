from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from user.models import EmailConfirmationToken

User = get_user_model()
PASSWORD = "strongpass123"
REGISTER_URL = reverse("user:create-user")
ME_URL = reverse("user:manage-user")


def make_user(email="test@example.com", is_verified=False):
    return User.objects.create_user(
        email=email,
        password=PASSWORD,
        first_name="John",
        last_name="Doe",
        is_verified=is_verified,
    )


def age_token(token, delta):
    EmailConfirmationToken.objects.filter(pk=token.pk).update(
        created_at=timezone.now() - delta
    )
    token.refresh_from_db()
