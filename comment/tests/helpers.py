from django.contrib.auth.models import AbstractUser
from django.urls import reverse

from comment.models import Comment
from post.models import Post
from post.tests.helpers import PostAPITestCase, make_post


def make_comment(
    author: AbstractUser,
    post: Post,
    content="Test comment",
) -> Comment:
    return Comment.objects.create(author=author, post=post, content=content)


class CommentAPITestCase(PostAPITestCase):
    def setUp(self):
        super().setUp()
        self.bob = self.make_author("bob@test.com", "bob")
        self.post = make_post(self.bob, title="bob post")
        self.comment_list_url = reverse("comment-list")

    @staticmethod
    def comment_detail_url(pk):
        return reverse("comment-detail", kwargs={"pk": pk})
