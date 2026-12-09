from rest_framework import status

from post.tests.helpers import PostAPITestCase, make_post
from shared.factories import create_user


class TestPostList(PostAPITestCase):
    @staticmethod
    def post_ids(res):
        return {item["id"] for item in res.data["results"]}

    def test_list_returns_posts_of_followed_authors(self):
        bob = self.make_author("bob@test.com", "bob")
        carol = self.make_author("carol@test.com", "carol", follow=False)
        bobs_post = make_post(bob, title="bob post")
        make_post(carol, title="carol post")

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(self.post_ids(res), {bobs_post.id})

    def test_list_excludes_own_posts(self):
        bob = self.make_author("bob@test.com", "bob")
        make_post(self.user, title="my post")
        bobs_post = make_post(bob, title="bob post")

        res = self.client.get(self.list_url)

        self.assertEqual(self.post_ids(res), {bobs_post.pk})

    def test_list_is_empty_when_following_nobody(self):
        bob = self.make_author("bob@test.com", "bob", follow=False)
        make_post(bob)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["results"], [])

    def test_list_is_ordered_newest_first(self):
        bob = self.make_author("bob@test.com", "bob")
        ids = [make_post(bob, title=f"post {i}").pk for i in range(3)]

        res = self.client.get(self.list_url)

        result_ids = [item["id"] for item in res.data["results"]]
        self.assertEqual(result_ids, sorted(ids, reverse=True))

    def test_list_is_cursor_paginated(self):
        res = self.client.get(self.list_url)

        for key in ("next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_returns_only_own_posts(self):
        bob = self.make_author("bob@test.com", "bob")
        my_post_1 = make_post(self.user, title="mine 1")
        my_post_2 = make_post(self.user, title="mine 2")
        make_post(bob, title="bob post")

        res = self.client.get(self.my_posts_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        ids = {item["id"] for item in res.data["results"]}
        self.assertEqual(ids, {my_post_1.pk, my_post_2.pk})

    def test_list_rejects_anonymous_user(self):
        self.client.force_authenticate(user=None)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_rejects_unverified_user(self):
        unverified = create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
