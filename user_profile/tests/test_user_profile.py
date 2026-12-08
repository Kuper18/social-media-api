from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from user_profile.models import Profile
from user_profile.serializers import ProfileSerializer


class TestUserProfile(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = self.create_user("user@test.com")
        self.client.force_authenticate(user=self.user)
        self.list_url = reverse("profile-list")
        self.detail_url = lambda pk: reverse(
            "profile-detail", kwargs={"pk": pk}
        )
        self.avatar_url = lambda pk: reverse(
            "profile-upload_avatar", kwargs={"pk": pk}
        )
        self.payload = {
            "nickname": "alice",
        }

    @staticmethod
    def create_user(email, is_verified=True):
        return get_user_model().objects.create_user(
            first_name="Test",
            last_name="Test",
            email=email,
            password="Password!",
            is_verified=is_verified,
        )

    @staticmethod
    def make_profile(user, nickname, **extra):
        return Profile.objects.create(user=user, nickname=nickname, **extra)

    def test_create_profile(self):
        res = self.client.post(self.list_url, data=self.payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Profile.objects.filter(pk=res.data["id"]).exists())

    def test_required_fields(self):
        res = self.client.post(self.list_url, data={})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicated_profile(self):
        self.make_profile(self.user, "alice")
        res = self.client.post(self.list_url, data=self.payload)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(1, Profile.objects.filter(user=self.user).count())

    def test_update_own_profile(self):
        profile = self.make_profile(self.user, "alice")
        self.payload.update(
            {
                "bio": "test bio",
                "city": "test city",
                "country": "test country",
                "education": "test education",
                "birthday": "18-09-2000",
            }
        )

        res = self.client.put(self.detail_url(profile.pk), data=self.payload)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        profile = Profile.objects.get(user=self.user)
        serializer = ProfileSerializer(profile, many=False)
        self.assertEqual(serializer.data, res.data)

    def test_update_other_profile(self):
        profile = self.make_profile(
            user=self.create_user(email="bob@test.com"),
            nickname="bob",
        )
        res = self.client.put(
            self.detail_url(profile.pk),
            data=self.payload,
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_profiles(self):
        self.make_profile(self.user, "alice")
        self.make_profile(self.create_user("bob@test.com"), "bob")
        self.make_profile(self.create_user("carol@test.com"), "carol")

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 3)
        nicknames = {item["nickname"] for item in res.data["results"]}
        self.assertEqual(nicknames, {"alice", "bob", "carol"})

    def test_list_profiles_is_paginated(self):
        self.make_profile(self.user, "alice")

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        for key in ("count", "next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_list_profiles_search_by_nickname(self):
        self.make_profile(self.user, "alice")
        self.make_profile(self.create_user("bob@test.com"), "bobby")
        self.make_profile(self.create_user("carol@test.com"), "carol")

        res = self.client.get(self.list_url, {"search": "bob"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["nickname"], "bobby")

    def test_list_profiles_search_is_case_insensitive(self):
        self.make_profile(self.user, "Alice")

        res = self.client.get(self.list_url, {"search": "aLiCe"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

    def test_list_profiles_search_no_match(self):
        self.make_profile(self.user, "alice")

        res = self.client.get(self.list_url, {"search": "zzz"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 0)

    def test_list_profiles_unauthenticated(self):
        self.client.force_authenticate(user=None)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_profiles_unverified_user(self):
        unverified = self.create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_own_profile(self):
        profile = self.make_profile(self.user, "alice")

        res = self.client.get(self.detail_url(profile.pk))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["id"], profile.pk)
        self.assertEqual(res.data["nickname"], profile.nickname)

    def test_retrieve_other_users_profile(self):
        other = self.create_user("bob@test.com")
        profile = self.make_profile(other, "bob")

        res = self.client.get(self.detail_url(profile.pk))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["nickname"], profile.nickname)

    def test_retrieve_profile_not_found(self):
        res = self.client.get(self.detail_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_should_not_delete_profile(self):
        profile = self.make_profile(self.user, "alice")
        res = self.client.delete(self.detail_url(profile.pk))
        self.assertEqual(res.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertTrue(Profile.objects.filter(user=self.user).exists())
