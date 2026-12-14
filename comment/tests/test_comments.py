from rest_framework import status

from comment.models import Comment
from comment.serilaizers.comment import (
    CommentListSerializer,
    CommentSerializer,
)
from comment.tests.helpers import CommentAPITestCase, make_comment
from post.tests.helpers import make_post
from shared.factories import create_user


class TestCommentList(CommentAPITestCase):
    @staticmethod
    def comment_ids(res):
        return {item["id"] for item in res.data["results"]}

    def test_list_comments(self):
        make_comment(self.user, self.post, "from alice")
        make_comment(self.bob, self.post, "from bob")

        res = self.client.get(self.comment_list_url, {"post": self.post.pk})
        comments = Comment.objects.filter(post=self.post).order_by(
            "-created_at"
        )
        serializer = CommentListSerializer(comments, many=True)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(serializer.data, res.data["results"])

    def test_list_empty(self):
        res = self.client.get(self.comment_list_url, {"post": self.post.pk})

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["results"], [])

    def test_post_query_param_is_required(self):
        res = self.client.get(self.comment_list_url)

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_is_cursor_paginated(self):
        res = self.client.get(self.comment_list_url, {"post": self.post.pk})

        for key in ("next", "previous", "results"):
            self.assertIn(key, res.data)

    def test_list_rejects_anonymous_user(self):
        self.client.force_authenticate(user=None)

        res = self.client.get(self.comment_list_url)

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_rejects_unverified_user(self):
        unverified = create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)

        res = self.client.get(self.comment_list_url)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class TestCommentCreate(CommentAPITestCase):
    def setUp(self):
        super().setUp()
        self.payload = {"content": "Test comment!", "post": self.post.pk}

    def create(self, payload=None):
        return self.client.post(
            self.comment_list_url,
            data=self.payload if payload is None else payload,
            format="json",
        )

    def test_create_comment(self):
        res = self.create()

        comment = Comment.objects.get(pk=res.data["id"])
        serializer = CommentSerializer(comment, many=False)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(serializer.data, res.data)

    def test_create_comment_sets_current_user_as_author(self):
        res = self.create()

        self.assertEqual(
            Comment.objects.get(pk=res.data["id"]).author, self.user
        )

    def test_create_comment_requires_content_and_post(self):
        for field in ("content", "post"):
            with self.subTest(missing=field):
                payload = dict(self.payload)
                payload.pop(field)

                res = self.create(payload)

                self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(field, res.data)

        self.assertFalse(Comment.objects.exists())

    def test_create_comment_on_nonexistent_post(self):
        self.payload["post"] = 999999
        res = self.create()
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class TestCommentUpdate(CommentAPITestCase):
    def setUp(self):
        super().setUp()
        self.comment = make_comment(self.user, self.post, "Old content")
        self.url = self.comment_detail_url(self.comment.pk)

    def test_put_updates_comment(self):
        res = self.client.put(
            self.url, {"content": "New content"}, format="json"
        )

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.content, "New content")

    def test_patch_updates_comment(self):
        res = self.client.patch(
            self.url, {"content": "New content"}, format="json"
        )

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.content, "New content")

    def test_put_requires_content(self):
        res = self.client.put(self.url, {}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_rejects_blank_content(self):
        res = self.client.patch(self.url, {"content": ""}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_cannot_move_comment_to_another_post(self):
        other_post = make_post(self.bob, title="other post")

        self.client.patch(self.url, {"post": other_post.pk}, format="json")

        self.comment.refresh_from_db()
        self.assertEqual(self.comment.post, self.post)

    def test_non_owner_cannot_update_comment(self):
        bobs_comment = make_comment(self.bob, self.post, "Bob's comment")

        res = self.client.patch(
            self.comment_detail_url(bobs_comment.pk),
            {"content": "Hacked"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_nonexistent_comment(self):
        res = self.client.patch(
            self.comment_detail_url(999999), {"content": "test"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)


class TestCommentDelete(CommentAPITestCase):
    def test_owner_can_delete_comment(self):
        comment = make_comment(self.user, self.post)

        res = self.client.delete(self.comment_detail_url(comment.pk))
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

    def test_non_owner_cannot_delete_comment(self):
        comment = make_comment(self.bob, self.post)

        res = self.client.delete(self.comment_detail_url(comment.pk))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())

    def test_delete_nonexistent_comment(self):
        res = self.client.delete(self.comment_detail_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_deleting_post_deletes_its_comments(self):
        make_comment(self.user, self.post)
        make_comment(self.bob, self.post)

        self.post.delete()

        self.assertFalse(Comment.objects.exists())
