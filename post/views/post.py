from django.db.models import (
    Count,
    Exists,
    OuterRef,
)
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from like.models import PostLike
from like.serializers.post_like import PostLikeSerializer
from post.filters import PostFilter
from post.models import Post
from post.permissions import IsPostOwnerOrReadOnly
from post.serializers import (
    PostImageSerializer,
    PostListSerializer,
    PostSerializer,
)
from shared import CursorPagination, IsAuthenticatedAndVerified


class PostViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet,
):
    queryset = Post.objects.all()
    permission_classes = (IsAuthenticatedAndVerified, IsPostOwnerOrReadOnly)
    pagination_class = CursorPagination
    filter_backends = (DjangoFilterBackend,)
    filterset_class = PostFilter

    def get_permissions(self):
        if self.action in ("list", "like"):
            permission_classes = (IsAuthenticatedAndVerified,)
        else:
            permission_classes = (
                IsAuthenticatedAndVerified,
                IsPostOwnerOrReadOnly,
            )

        return [permission() for permission in permission_classes]

    def get_serializer_class(self):
        serializer = PostSerializer

        if self.action in ("list", "liked_posts"):
            serializer = PostListSerializer

        if self.action == "upload_post_image":
            serializer = PostImageSerializer

        if self.action == "like":
            serializer = PostLikeSerializer

        return serializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "my_posts":
            queryset = queryset.prefetch_related("tags")

        if self.action in ("list", "liked_posts"):
            queryset = (
                queryset.filter(author__followers__follower=self.request.user)
                .select_related("author__profile")
                .prefetch_related("tags")
                .annotate(
                    comments_count=Count("comments", distinct=True),
                    likes_count=Count("likes", distinct=True),
                    is_liked=Exists(
                        PostLike.objects.filter(
                            post=OuterRef("pk"),
                            user=self.request.user,
                        )
                    ),
                )
            )

        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["GET"], url_path="my")
    def my_posts(self, request: Request) -> Response:
        queryset = self.get_queryset().filter(author=request.user)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)

        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=["GET"], url_path="liked")
    def liked_posts(self, request: Request) -> Response:
        queryset = self.get_queryset().filter(likes__user=request.user)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)

        return self.get_paginated_response(serializer.data)

    @action(detail=True, methods=["POST"], url_path="upload-image")
    def upload_post_image(self, request: Request, pk=None) -> Response:
        post = self.get_object()
        serializer = self.get_serializer(post, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["POST", "DELETE"], url_path="like")
    def like(self, request: Request, pk=None) -> Response:
        post = self.get_object()

        if request.method == "POST":
            serializer = self.get_serializer(
                data={"post": post.pk},
                context={"request": request},
            )
            serializer.is_valid(raise_exception=True)
            serializer.save(user=request.user)

            return Response(
                {"detail": "You liked the post."},
                status=status.HTTP_201_CREATED,
            )

        is_deleted, _ = PostLike.objects.filter(
            post=post,
            user=request.user,
        ).delete()

        if not is_deleted:
            return Response(
                {"detail": "Like not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)
