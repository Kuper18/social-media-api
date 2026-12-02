from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets

from comment.filters import CommentFilter
from comment.models import Comment
from comment.models.serilaizers import CommentSerializer
from comment.permissions import IsCommentOwnerOrReadOnly
from shared import (
    CursorPagination,
    IsAuthenticatedAndVerified,
)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = (
        IsAuthenticatedAndVerified,
        IsCommentOwnerOrReadOnly,
    )
    pagination_class = CursorPagination
    filter_backends = (DjangoFilterBackend,)
    filterset_class = CommentFilter

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
