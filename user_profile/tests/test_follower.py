from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from shared.factories import create_user
from user_profile.models import Follower
from user_profile.tests.helpers import make_profile


class TestProfileFollow(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.alice = create_user("alice@test.com", is_verified=True)
        self.bob = create_user("bob@test.com", is_verified=True)
        self.carol = create_user("carol@test.com", is_verified=True)
        self.alice_profile = make_profile(self.alice, "alice")
        self.bob_profile = make_profile(self.bob, "bob")
        self.carol_profile = make_profile(self.carol, "carol")
        self.client.force_authenticate(user=self.alice)

        self.follow_url = lambda pk: reverse(
            "profile-follow", kwargs={"pk": pk}
        )
        self.followers_url = lambda pk: reverse(
            "profile-followers", kwargs={"pk": pk}
        )
        self.following_url = lambda pk: reverse(
            "profile-following", kwargs={"pk": pk}
        )

    @staticmethod
    def nicknames(res):
        return {item["nickname"] for item in res.data["results"]}

    def test_follow_user(self):
        res = self.client.post(self.follow_url(self.bob_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Follower.objects.filter(
                follower=self.alice, following=self.bob
            ).exists()
        )

    def test_follow_is_one_directional(self):
        self.client.post(self.follow_url(self.bob_profile.pk))

        self.assertFalse(
            Follower.objects.filter(
                follower=self.bob, following=self.alice
            ).exists()
        )

    def test_follow_same_user_twice(self):
        self.client.post(self.follow_url(self.bob_profile.pk))

        res = self.client.post(self.follow_url(self.bob_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            Follower.objects.filter(
                follower=self.alice, following=self.bob
            ).count(),
            1,
        )

    def test_cannot_follow_yourself(self):
        res = self.client.post(self.follow_url(self.alice_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Follower.objects.exists())

    def test_follow_nonexistent_profile(self):
        res = self.client.post(self.follow_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(Follower.objects.exists())

    def test_unfollow_user(self):
        Follower.objects.create(follower=self.alice, following=self.bob)

        res = self.client.delete(self.follow_url(self.bob_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Follower.objects.exists())

    def test_unfollow_user_you_do_not_follow(self):
        res = self.client.delete(self.follow_url(self.bob_profile.pk))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_unfollow_keeps_reverse_relationship(self):
        Follower.objects.create(follower=self.alice, following=self.bob)
        Follower.objects.create(follower=self.bob, following=self.alice)

        self.client.delete(self.follow_url(self.bob_profile.pk))

        self.assertFalse(
            Follower.objects.filter(
                follower=self.alice, following=self.bob
            ).exists()
        )
        self.assertTrue(
            Follower.objects.filter(
                follower=self.bob, following=self.alice
            ).exists()
        )

    def test_unfollow_does_not_remove_other_users_follows(self):
        Follower.objects.create(follower=self.carol, following=self.bob)

        res = self.client.delete(self.follow_url(self.bob_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(
            Follower.objects.filter(
                follower=self.carol, following=self.bob
            ).exists()
        )

    def test_unfollow_nonexistent_profile(self):
        res = self.client.delete(self.follow_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_followers_list(self):
        Follower.objects.create(follower=self.alice, following=self.bob)
        Follower.objects.create(follower=self.carol, following=self.bob)
        Follower.objects.create(follower=self.bob, following=self.carol)

        res = self.client.get(self.followers_url(self.bob_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)
        self.assertEqual(self.nicknames(res), {"alice", "carol"})

    def test_followers_list_is_paginated(self):
        res = self.client.get(self.followers_url(self.bob_profile.pk))

        for key in ("count", "next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_followers_list_nonexistent_profile(self):
        res = self.client.get(self.followers_url(999999))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_following_list(self):
        Follower.objects.create(follower=self.bob, following=self.alice)
        Follower.objects.create(follower=self.bob, following=self.carol)
        Follower.objects.create(follower=self.alice, following=self.bob)

        res = self.client.get(self.following_url(self.bob_profile.pk))

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)
        self.assertEqual(self.nicknames(res), {"alice", "carol"})

    def test_following_list_is_paginated(self):
        res = self.client.get(self.following_url(self.bob_profile.pk))

        for key in ("count", "next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_following_list_nonexistent_profile(self):
        res = self.client.get(self.following_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_reject_anonymous_users(self):
        self.client.force_authenticate(user=None)
        res = self.client.post(self.follow_url(self.bob_profile.pk))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_reject_unverified_users(self):
        unverified = create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)
        res = self.client.post(self.follow_url(self.bob_profile.pk))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
