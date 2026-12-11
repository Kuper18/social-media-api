from rest_framework import status

from post.tests.helpers import PostAPITestCase, make_like, make_post
from shared.factories import create_user


class TestPostList(PostAPITestCase):
    def setUp(self):
        super().setUp()
        self.bob = self.make_author("bob@test.com", "bob")
        self.carol = self.make_author("carol@test.com", "carol")

    @staticmethod
    def post_ids(res):
        return {item["id"] for item in res.data["results"]}

    def test_list_returns_posts_of_followed_authors(self):
        bob_post = make_post(self.bob, title="bob post")
        carol_post = make_post(self.carol, title="carol post")

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(self.post_ids(res), {bob_post.id, carol_post.id})

    def test_list_excludes_own_posts(self):
        make_post(self.user, title="my post")
        bobs_post = make_post(self.bob, title="bob post")

        res = self.client.get(self.list_url)

        self.assertEqual(self.post_ids(res), {bobs_post.pk})

    def test_list_is_empty_when_following_nobody(self):
        john = self.make_author("john@test.com", "john", follow=False)
        make_post(john)

        res = self.client.get(self.list_url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["results"], [])

    def test_list_is_ordered_newest_first(self):
        ids = [make_post(self.bob, title=f"post {i}").pk for i in range(3)]

        res = self.client.get(self.list_url)

        result_ids = [item["id"] for item in res.data["results"]]
        self.assertEqual(result_ids, sorted(ids, reverse=True))

    def test_list_is_cursor_paginated(self):
        res = self.client.get(self.list_url)

        for key in ("next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_returns_only_own_posts(self):
        my_post_1 = make_post(self.user, title="mine 1")
        my_post_2 = make_post(self.user, title="mine 2")
        make_post(self.bob, title="bob post")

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

    def test_list_liked_posts(self):
        bob_post = make_post(self.bob, title="bob post")
        carol_post = make_post(self.carol, title="carol post")
        make_like(self.user, bob_post)
        make_like(self.user, carol_post)

        res = self.client.get(self.liked_posts_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(self.post_ids(res), {bob_post.id, carol_post.id})

    def test_liked_posts_do_not_include_unliked_post(self):
        post = make_post(self.bob)
        self.client.post(self.like_url(post.pk))
        self.client.delete(self.like_url(post.pk))

        res = self.client.get(self.liked_posts_url)

        self.assertEqual(res.data["results"], [])
