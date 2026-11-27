from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

from post.models import Post
from post.permissions import IsPostOwnerOrReadOnly
from post.serializers.post import PostListSerializer, PostSerializer
from shared.permissions import IsAuthenticatedAndVerified


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    permission_classes = (IsAuthenticatedAndVerified, IsPostOwnerOrReadOnly)

    def get_serializer_class(self):
        serializer = PostSerializer
        if self.action == "list":
            serializer = PostListSerializer

        return serializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "list":
            queryset = (
                queryset.filter(author__followers__follower=self.request.user)
                .select_related("author__profile")
                .prefetch_related("tags")
            )

        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["GET"], url_path="my")
    def my_posts(self, request: Request) -> Response:
        queryset = self.get_queryset().filter(author=request.user)
        serializer = self.get_serializer(queryset, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)
