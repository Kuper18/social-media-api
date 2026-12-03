from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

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

    def get_serializer_class(self):
        serializer = PostSerializer

        if self.action == "list":
            serializer = PostListSerializer

        if self.action == "upload_post_image":
            serializer = PostImageSerializer

        return serializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "my_posts":
            queryset = queryset.prefetch_related("tags")

        if self.action == "list":
            queryset = (
                queryset.filter(author__followers__follower=self.request.user)
                .select_related("author__profile")
                .prefetch_related("tags")
                .annotate(comments_count=Count("comments"))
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

    @action(detail=True, methods=["POST"], url_path="upload-image")
    def upload_post_image(self, request: Request, pk=None) -> Response:
        post = self.get_object()
        serializer = self.get_serializer(post, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)
