from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from shared.factories import create_user
from user_profile.models import Profile
from user_profile.serializers import ProfileSerializer
from user_profile.tests.helpers import make_profile


class TestUserProfile(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = create_user("user@test.com")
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

    def test_create_profile(self):
        res = self.client.post(self.list_url, data=self.payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Profile.objects.filter(pk=res.data["id"]).exists())

    def test_required_fields(self):
        res = self.client.post(self.list_url, data={})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicated_profile(self):
        make_profile(self.user, "alice")
        res = self.client.post(self.list_url, data=self.payload)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(1, Profile.objects.filter(user=self.user).count())

    def test_update_own_profile(self):
        profile = make_profile(self.user, "alice")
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
        profile = make_profile(
            user=create_user(email="bob@test.com"),
            nickname="bob",
        )
        res = self.client.put(
            self.detail_url(profile.pk),
            data=self.payload,
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_profiles(self):
        make_profile(self.user, "alice")
        make_profile(create_user("bob@test.com"), "bob")
        make_profile(create_user("carol@test.com"), "carol")

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 3)
        nicknames = {item["nickname"] for item in res.data["results"]}
        self.assertEqual(nicknames, {"alice", "bob", "carol"})

    def test_list_profiles_is_paginated(self):
        make_profile(self.user, "alice")

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        for key in ("count", "next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_list_profiles_search_by_nickname(self):
        make_profile(self.user, "alice")
        make_profile(create_user("bob@test.com"), "bobby")
        make_profile(create_user("carol@test.com"), "carol")

        res = self.client.get(self.list_url, {"search": "bob"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["nickname"], "bobby")

    def test_list_profiles_search_is_case_insensitive(self):
        make_profile(self.user, "Alice")

        res = self.client.get(self.list_url, {"search": "aLiCe"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

    def test_list_profiles_search_no_match(self):
        make_profile(self.user, "alice")

        res = self.client.get(self.list_url, {"search": "zzz"})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 0)

    def test_list_profiles_unauthenticated(self):
        self.client.force_authenticate(user=None)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_profiles_unverified_user(self):
        unverified = create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_own_profile(self):
        profile = make_profile(self.user, "alice")

        res = self.client.get(self.detail_url(profile.pk))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["id"], profile.pk)
        self.assertEqual(res.data["nickname"], profile.nickname)

    def test_retrieve_other_users_profile(self):
        other = create_user("bob@test.com")
        profile = make_profile(other, "bob")

        res = self.client.get(self.detail_url(profile.pk))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["nickname"], profile.nickname)

    def test_retrieve_profile_not_found(self):
        res = self.client.get(self.detail_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_should_not_delete_profile(self):
        profile = make_profile(self.user, "alice")
        res = self.client.delete(self.detail_url(profile.pk))
        self.assertEqual(res.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertTrue(Profile.objects.filter(user=self.user).exists())
