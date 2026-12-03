from rest_framework import serializers

from comment.models import Comment
from user_profile.serializers.profile import ProfileListSerializer


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = (
            "id",
            "content",
            "post",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


class CommentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = (
            "id",
            "content",
        )
        read_only_fields = ("id",)


class CommentListSerializer(serializers.ModelSerializer):
    author = ProfileListSerializer(
        many=False,
        read_only=True,
        source="author.profile",
    )

    class Meta:
        model = Comment
        fields = (
            "id",
            "content",
            "author",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields
