from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status

from post.tests.helpers import PostAPITestCase, make_post
from shared.factories import make_image


class TestPostUploadImage(PostAPITestCase):
    def setUp(self):
        super().setUp()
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

        self.post = make_post(self.user)
        self.url = self.upload_image_url(self.post.pk)

    def test_owner_can_upload_image(self):
        res = self.client.post(
            self.url, {"image": make_image()}, format="multipart"
        )

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(set(res.data), {"id", "image"})
        self.post.refresh_from_db()
        self.assertTrue(self.post.image)
        self.assertTrue(self.post.image.storage.exists(self.post.image.name))

    def test_non_owner_cannot_upload_image(self):
        bob = self.make_author("bob@test.com", "bob")
        bobs_post = make_post(bob)

        res = self.client.post(
            self.upload_image_url(bobs_post.pk),
            {"image": make_image()},
            format="multipart",
        )

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        bobs_post.refresh_from_db()
        self.assertFalse(bobs_post.image)

    def test_upload_invalid_file(self):
        fake = SimpleUploadedFile(
            "image.png", b"not-an-image", content_type="image/png"
        )
        res = self.client.post(self.url, {"image": fake}, format="multipart")

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.post.refresh_from_db()
        self.assertFalse(self.post.image)

    def test_upload_without_file(self):
        res = self.client.post(self.url, {}, format="multipart")

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_upload_to_nonexistent_post(self):
        res = self.client.post(
            self.upload_image_url(999999),
            {"image": make_image()},
            format="multipart",
        )

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_upload_rejects_anonymous_user(self):
        self.client.force_authenticate(user=None)

        res = self.client.post(
            self.url, {"image": make_image()}, format="multipart"
        )

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
