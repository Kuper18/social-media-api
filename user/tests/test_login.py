from unittest.mock import patch

from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle

from user.tests.helpers import PASSWORD, make_user
from user.tests.test_user import ME_URL

LOGIN_URL = reverse("user:login-user")


class TestLogin(APITestCase):
    def setUp(self):
        cache.clear()

    def login(self, email="test@example.com", password=PASSWORD):
        return self.client.post(
            LOGIN_URL, {"email": email, "password": password}
        )

    def test_verified_user_gets_tokens(self):
        make_user(is_verified=True)
        res = self.login()

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_unverified_user_rejected(self):
        make_user()
        res = self.login()

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(res.data["detail"].code, "email_not_verified")
        self.assertNotIn("access", res.data)

    def test_wrong_password(self):
        make_user(is_verified=True)
        res = self.login(password="wrong")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unverified_user_wrong_password_does_not_leak_status(self):
        make_user(is_verified=False)
        res = self.login(password="wrong")

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotEqual(res.data["detail"].code, "email_not_verified")

    def test_unknown_email(self):
        res = self.login(email="nobody@example.com")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_inactive_user_rejected(self):
        make_user()
        res = self.login()
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_is_throttled(self):
        make_user()
        with patch.object(
            ScopedRateThrottle, "THROTTLE_RATES", {"login": "2/min"}
        ):
            self.login(password="wrong")
            self.login(password="wrong")
            res = self.login(password="wrong")

        self.assertEqual(res.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_access_token_works_on_protected_endpoint(self):
        make_user(is_verified=True)
        res = self.login()
        access = res.data["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.get(ME_URL)

        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_unverified_user_cannot_access_protected_endpoint(self):
        user = make_user(is_verified=True)
        res = self.login()
        access = res.data["access"]
        user.is_verified = False
        user.save()

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        res = self.client.get(ME_URL)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
