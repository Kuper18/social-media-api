from rest_framework import status

from like.models import PostLike
from post.models import Post
from post.tests.helpers import PostAPITestCase, make_like, make_post
from shared.factories import create_user


class TestPostLike(PostAPITestCase):
    def setUp(self):
        super().setUp()
        self.bob = self.make_author("bob@test.com", "bob")
        self.post = make_post(self.bob, title="bob post")
        self.url = self.like_url(self.post.pk)

    def like_exists(self, user=None):
        return PostLike.objects.filter(
            post=self.post, user=user or self.user
        ).exists()

    def test_like_post(self):
        res = self.client.post(self.url)

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(self.like_exists())

    def test_like_same_post_twice(self):
        self.client.post(self.url)

        res = self.client.post(self.url)

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            PostLike.objects.filter(post=self.post, user=self.user).count(), 1
        )

    def test_like_nonexistent_post(self):
        res = self.client.post(self.like_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_unlike_post(self):
        make_like(self.user, self.post)

        res = self.client.delete(self.url)

        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(self.like_exists())
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_unlike_post_you_did_not_like(self):
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_unlike_nonexistent_post(self):
        res = self.client.delete(self.like_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_like_endpoints_reject_anonymous_users(self):
        self.client.force_authenticate(user=None)
        res = self.client.post(self.url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_like_endpoints_reject_unverified_users(self):
        unverified = create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)
        res = self.client.post(self.url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
