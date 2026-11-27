from rest_framework import viewsets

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

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
