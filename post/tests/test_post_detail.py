from rest_framework import status

from post.models import Post, Tag
from post.serializers import PostSerializer
from post.tests.helpers import PostAPITestCase, make_post
from shared.factories import create_user


class TestPostCreate(PostAPITestCase):
    def setUp(self):
        super().setUp()
        self.payload: dict[str, str | list[str]] = {
            "title": "My title",
            "content": "My content",
        }

    def create(self, payload=None):
        return self.client.post(
            self.list_url,
            data=self.payload if payload is None else payload,
        )

    def test_create_post(self):
        res = self.create()

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        post = Post.objects.get(pk=res.data["id"])
        serializer = PostSerializer(post, many=False)
        self.assertEqual(serializer.data, res.data)

    def test_create_post_sets_current_user_as_author(self):
        res = self.create()

        self.assertEqual(Post.objects.get(pk=res.data["id"]).author, self.user)

    def test_create_post_with_tags(self):
        tags = ["test-1", "test-2"]
        self.payload.update({"tags_data": tags})

        res = self.create()

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(set(res.data["tags"]), set(tags))
        post = Post.objects.get(pk=res.data["id"])
        self.assertEqual(
            set(post.tags.values_list("name", flat=True)),
            set(tags),
        )

    def test_create_post_normalizes_tags(self):
        tags = ["TEST-1", "   test-2  "]
        self.payload.update({"tags_data": tags})

        res = self.create()

        self.assertEqual(set(res.data["tags"]), {"test-1", "test-2"})

    def test_require_title_and_content(self):
        res = self.create(dict({}))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Post.objects.exists())

    def test_create_post_rejects_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.create()
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_post_rejects_unverified_user(self):
        unverified = create_user("unverified@test.com", is_verified=False)
        self.client.force_authenticate(user=unverified)
        res = self.create()
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class TestPostUpdate(PostAPITestCase):
    def setUp(self):
        super().setUp()
        self.post = make_post(
            self.user,
            title="Old title",
            content="Old content",
            tags=["test"],
        )
        self.url = self.detail_url(self.post.pk)

    def tag_names(self):
        return set(self.post.tags.values_list("name", flat=True))

    def test_put_updates_post(self):
        res = self.client.put(
            self.url,
            {
                "title": "New title",
                "content": "New content",
                "tags_data": ["new-tag"],
            },
        )
        self.post.refresh_from_db()
        serializer = PostSerializer(self.post, many=False)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(serializer.data, res.data)

    def test_require_title_and_content(self):
        res = self.client.put(self.url, {"title": "Only title"})

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("content", res.data)

    def test_patch_updates_only_given_fields(self):
        res = self.client.patch(self.url, {"title": "New title"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "New title")
        self.assertEqual(self.post.content, "Old content")

    def test_patch_without_tags_data_keeps_tags(self):
        self.client.patch(self.url, {"title": "New title"})

        self.assertEqual(self.tag_names(), {"test"})

    def test_replace_tags(self):
        tags = ["django", "drf"]
        res = self.client.patch(
            self.url,
            {"tags_data": tags},
        )

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(set(res.data["tags"]), set(tags))
        self.assertEqual(self.tag_names(), set(tags))

    def test_update_with_empty_tags_clears_tags(self):
        res = self.client.patch(self.url, {"tags_data": []}, format="json")

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["tags"], [])
        self.assertEqual(self.tag_names(), set())

    def test_patch_keeps_removed_tag_in_database(self):
        self.client.patch(self.url, {"tags_data": []}, format="json")

        self.assertTrue(Tag.objects.filter(name="test").exists())

    def test_patch_rejects_blank_title(self):
        res = self.client.patch(self.url, {"title": ""})

        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Old title")

    def test_non_owner_cannot_update_post(self):
        bob = self.make_author("bob@test.com", "bob")
        bobs_post = make_post(bob, title="Bob's title")

        res = self.client.patch(
            self.detail_url(bobs_post.pk),
            {"title": "test"},
        )

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        bobs_post.refresh_from_db()
        self.assertEqual(bobs_post.title, "Bob's title")

    def test_update_nonexistent_post(self):
        res = self.client.patch(
            self.detail_url(999999),
            {"title": "test"},
        )

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_rejects_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.patch(self.url, {"title": "test"})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class TestPostDelete(PostAPITestCase):
    def test_owner_can_delete_post(self):
        post = make_post(self.user)

        res = self.client.delete(self.detail_url(post.pk))

        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_delete_keeps_tags_in_database(self):
        post = make_post(self.user, tags=["test"])

        self.client.delete(self.detail_url(post.pk))

        self.assertTrue(Tag.objects.filter(name="test").exists())

    def test_non_owner_cannot_delete_post(self):
        bob = self.make_author("bob@test.com", "bob")
        post = make_post(bob)

        res = self.client.delete(self.detail_url(post.pk))

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Post.objects.filter(pk=post.pk).exists())

    def test_delete_nonexistent_post(self):
        res = self.client.delete(self.detail_url(999999))

        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_rejects_anonymous_user(self):
        post = make_post(self.user)
        self.client.force_authenticate(user=None)

        res = self.client.delete(self.detail_url(post.pk))

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertTrue(Post.objects.filter(pk=post.pk).exists())
