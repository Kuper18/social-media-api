from rest_framework_simplejwt.views import (
    TokenRefreshView as JWTokenRefreshView,
)

from user.serializers import VerifiedTokenRefreshSerializer


class TokenRefreshView(JWTokenRefreshView):
    serializer_class = VerifiedTokenRefreshSerializer
