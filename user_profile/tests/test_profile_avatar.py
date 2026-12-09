from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from shared.factories import create_user, make_image
from user_profile.tests.helpers import make_profile


class TestProfileAvatar(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = create_user("user@test.com")
        self.profile = make_profile(self.user, "alice")
        self.client.force_authenticate(user=self.user)
        self.avatar_url = lambda pk: reverse(
            "profile-upload-avatar", kwargs={"pk": pk}
        )
        storage_override = override_settings(
            STORAGES={
                **settings.STORAGES,
                "default": {
                    "BACKEND": "django.core.files.storage.InMemoryStorage"
                },
            }
        )
        storage_override.enable()
        self.addCleanup(storage_override.disable)

    def test_upload_avatar(self):
        res = self.client.post(
            self.avatar_url(self.profile.pk),
            {"avatar": make_image()},
            format="multipart",
        )

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.avatar)
        self.assertTrue(
            self.profile.avatar.storage.exists(self.profile.avatar.name)
        )

    def test_upload_avatar_to_other_users_profile(self):
        other = create_user("bob@test.com")
        profile = make_profile(other, "bob")

        res = self.client.post(
            self.avatar_url(profile.pk),
            {"avatar": make_image()},
            format="multipart",
        )

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        profile.refresh_from_db()
        self.assertFalse(profile.avatar)

    def test_upload_avatar_invalid_file(self):
        fake_image = SimpleUploadedFile(
            "avatar.png", b"not-an-image", content_type="image/png"
        )

        res = self.client.post(
            self.avatar_url(self.profile.pk),
            {"avatar": fake_image},
            format="multipart",
        )

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.avatar)

    def test_upload_avatar_without_file(self):
        res = self.client.post(
            self.avatar_url(self.profile.pk), {}, format="multipart"
        )

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_upload_avatar_profile_not_found(self):
        res = self.client.post(
            self.avatar_url(999999),
            {"avatar": make_image()},
            format="multipart",
        )

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
