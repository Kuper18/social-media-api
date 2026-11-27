from rest_framework import viewsets

from post.models import Post
from post.serializers.post import PostListSerializer, PostSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()

    def get_serializer_class(self):
        serializer = PostSerializer
        if self.action == "list":
            serializer = PostListSerializer

        return serializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
