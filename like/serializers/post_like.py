from rest_framework import serializers

from like.models import PostLike


class PostLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostLike
        fields = ("id", "user", "post")
        read_only_fields = ("id",)
