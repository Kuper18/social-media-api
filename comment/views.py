from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from comment.filters import CommentFilter
from comment.models import Comment
from comment.permissions import IsCommentOwnerOrReadOnly
from comment.serilaizers import CommentSerializer
from comment.serilaizers.comment import (
    CommentListSerializer,
    CommentUpdateSerializer,
)
from shared import (
    CursorPagination,
    IsAuthenticatedAndVerified,
)


class CommentViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet,
):
    queryset = Comment.objects.all()
    permission_classes = (
        IsAuthenticatedAndVerified,
        IsCommentOwnerOrReadOnly,
    )
    pagination_class = CursorPagination
    filter_backends = (DjangoFilterBackend,)
    filterset_class = CommentFilter

    def get_serializer_class(self):
        serializer = CommentSerializer

        if self.action in ("update", "partial_update"):
            serializer = CommentUpdateSerializer

        if self.action == "list":
            serializer = CommentListSerializer

        return serializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "list":
            queryset = queryset.select_related("author__profile")

        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
