from unittest.mock import patch

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase

from user.tests.helpers import PASSWORD, make_user

FORGOT_URL = reverse("user:forgot-password")
NEW_PASSWORD = "Password@1"


def reset_url(uid: str, token: str) -> str:
    return reverse(
        "user:reset-password", kwargs={"uidb64": uid, "token": token}
    )


def make_reset_link_parts(user: AbstractUser) -> tuple[str, str]:
    return (
        urlsafe_base64_encode(force_bytes(user.pk)),
        default_token_generator.make_token(user),
    )


class TestForgotPassword(APITestCase):
    def setUp(self):
        cache.clear()

    @patch("user.views.forgot_password.send_password_reset_email")
    def test_existing_email_sends_reset_mail(self, mock_task):
        user = make_user()

        res = self.client.post(FORGOT_URL, {"email": user.email})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        mock_task.delay.assert_called_once()
        kwargs = mock_task.delay.call_args.kwargs
        self.assertEqual(kwargs["user_email"], user.email)
        self.assertEqual(
            force_str(urlsafe_base64_decode(kwargs["uid"])), str(user.pk)
        )
        self.assertTrue(
            default_token_generator.check_token(user, kwargs["token"])
        )

    @patch("user.views.forgot_password.send_password_reset_email")
    def test_unknown_email_sends_nothing(self, mock_task):
        unknown = self.client.post(FORGOT_URL, {"email": "nobody@example.com"})

        self.assertEqual(unknown.status_code, status.HTTP_200_OK)
        mock_task.delay.assert_not_called()

    @patch("user.views.forgot_password.send_password_reset_email")
    def test_invalid_email_rejected(self, mock_task):
        res = self.client.post(FORGOT_URL, {"email": "not-an-email"})

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        mock_task.delay.assert_not_called()

    def test_missing_email_rejected(self):
        res = self.client.post(FORGOT_URL, {})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class TestResetPassword(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = make_user(is_verified=True)
        self.uid, self.token = make_reset_link_parts(self.user)

    def reset(
        self,
        uid=None,
        token=None,
        password=NEW_PASSWORD,
        confirmed_password=NEW_PASSWORD,
    ):
        url = reset_url(uid or self.uid, token or self.token)
        return self.client.post(
            url,
            {"new_password": password, "confirm_password": confirmed_password},
        )

    def test_valid_reset_changes_password(self):
        res = self.reset()

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertFalse(self.user.check_password(PASSWORD))

    def test_passwords_matched(self):
        res = self.reset(confirmed_password="another-pass-789")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_token(self):
        res = self.reset(token="bad-token")

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_garbage_uid(self):
        res = self.reset(uid="!!!")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_uid_of_nonexistent_user(self):
        uid = urlsafe_base64_encode(force_bytes(999999))
        res = self.reset(uid=uid)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_of_another_user_rejected(self):
        other = make_user("other@example.com")
        _, other_token = make_reset_link_parts(other)

        res = self.reset(token=other_token)  # my uid, someone else's token
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_cannot_be_reused(self):
        self.assertEqual(self.reset().status_code, status.HTTP_200_OK)

        res = self.reset(password="another-pass-789")

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))

    def test_missing_new_password(self):
        res = self.client.post(reset_url(self.uid, self.token), {})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
