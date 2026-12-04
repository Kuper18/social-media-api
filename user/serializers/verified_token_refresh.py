from typing import Any

from django.contrib.auth import get_user_model
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings


class VerifiedTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs: dict[str, Any]) -> dict[str, str]:
        refresh = self.token_class(attrs["refresh"])

        user_id = refresh.payload.get(api_settings.USER_ID_CLAIM, None)
        user_model = get_user_model()
        user = user_model.objects.filter(pk=user_id).first()

        if user is None:
            raise AuthenticationFailed("User not found.")

        if not user.is_verified:
            raise AuthenticationFailed("User not verified.")

        return super().validate(attrs)
