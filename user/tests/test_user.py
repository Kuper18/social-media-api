from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from user.models import EmailConfirmationToken
from user.tests.helpers import ME_URL, REGISTER_URL, User


class TestUserAPI(APITestCase):
    def setUp(self):
        self.payload = {
            "email": "test@example.com",
            "password": "strongpass123",
            "first_name": "John",
            "last_name": "Doe",
        }

    @patch("user.views.user.send_confirmation_email")
    def test_create_user(self, mock_task):
        res = self.client.post(REGISTER_URL, self.payload)

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email=self.payload["email"])
        self.assertTrue(user.check_password(self.payload["password"]))
        self.assertFalse(user.is_verified)
        self.assertTrue(
            EmailConfirmationToken.objects.filter(user=user).exists()
        )
        mock_task.delay_on_commit.assert_called_once()

    def test_cannot_set_is_verified_on_register(self):
        self.client.post(REGISTER_URL, {**self.payload, "is_verified": True})
        self.assertFalse(
            User.objects.get(email=self.payload["email"]).is_verified
        )

    @patch("user.serializers.user.send_confirmation_email")
    def test_email_change_resets_verification(self, mock_task):
        user = User.objects.create_user(**self.payload)
        user.is_verified = True
        user.save()
        self.client.force_authenticate(user)

        res = self.client.patch(ME_URL, {"email": "new@example.com"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertFalse(user.is_verified)
        mock_task.delay_on_commit.assert_called_once()
