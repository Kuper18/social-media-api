from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from user.tests.helpers import User, make_user
from user.tests.test_user import ME_URL

REFRESH_URL = reverse("user:token-refresh")


class TestTokenRefresh(APITestCase):
    def refresh(self, token):
        return self.client.post(REFRESH_URL, {"refresh": str(token)})

    def test_verified_user_gets_new_access(self):
        user = make_user(is_verified=True)
        res = self.refresh(RefreshToken.for_user(user))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)

    def test_unverified_user_rejected(self):
        user = make_user()
        res = self.refresh(RefreshToken.for_user(user))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_becomes_unverified_after_token_issued(self):
        user = make_user()
        token = RefreshToken.for_user(user)
        User.objects.filter(pk=user.pk).update(is_verified=False)

        res = self.refresh(token)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_deleted_user_rejected(self):
        user = make_user()
        token = RefreshToken.for_user(user)
        user.delete()

        res = self.refresh(token)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_token(self):
        res = self.refresh("not-a-real-token")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_missing_refresh_field(self):
        res = self.client.post(REFRESH_URL, {})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("user.serializers.user.send_confirmation_email")
    def test_email_change_blocks_refresh(self, _mock_task):
        user = make_user()
        token = RefreshToken.for_user(user)

        self.client.force_authenticate(user)
        self.client.patch(ME_URL, {"email": "new@example.com"})
        self.client.force_authenticate(None)

        res = self.refresh(token)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
