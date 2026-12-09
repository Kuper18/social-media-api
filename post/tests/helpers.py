from django.contrib.auth.models import AbstractUser
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from post.models import Post, Tag
from shared.factories import create_user
from user_profile.models import Follower
from user_profile.tests.helpers import make_profile


def make_post(
    author: AbstractUser,
    title: str = "Test title",
    content: str = "Test content",
    tags: None | list[str] = None,
) -> Post:
    post = Post.objects.create(author=author, title=title, content=content)

    if tags:
        post.tags.set([Tag.objects.get_or_create(name=tag)[0] for tag in tags])

    return post


class PostAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = create_user(email="alice@test.com")
        self.profile = make_profile(self.user, "alice")
        self.client.force_authenticate(user=self.user)

        self.list_url = reverse("post-list")
        self.my_posts_url = reverse("post-my-posts")

    @staticmethod
    def detail_url(pk: int):
        return reverse("post-detail", kwargs={"pk": pk})

    @staticmethod
    def upload_image_url(pk: int):
        return reverse("post-upload-post-image", kwargs={"pk": pk})

    def make_author(self, email: str, nickname: str, follow: bool = True):
        author = create_user(email=email)
        make_profile(author, nickname)

        if follow:
            Follower.objects.create(follower=self.user, following=author)

        return author
