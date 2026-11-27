from django.db.transaction import atomic
from rest_framework import serializers

from post.models import Post, Tag
from post.serializers.tag import TagSerializer
from user_profile.serializers.profile import ProfileListSerializer


class PostSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, allow_empty=True, write_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "image",
            "content",
            "tags",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "image", "created_at", "updated_at")

    @staticmethod
    def _get_tag_instances(tags_data: list[dict]) -> list[Tag]:
        tags = []

        for tag in tags_data:
            created_tag, _ = Tag.objects.get_or_create(**tag)
            tags.append(created_tag)

        return tags

    @atomic
    def create(self, validated_data):
        tags_data = validated_data.pop("tags", None)
        post = Post.objects.create(**validated_data)

        if tags_data is not None:
            tags = self._get_tag_instances(tags_data)
            post.tags.set(tags)

        return post

    @atomic
    def update(self, instance, validated_data):
        tags_data = validated_data.pop("tags", None)
        post = super().update(instance, validated_data)

        if tags_data is not None:
            tags = self._get_tag_instances(tags_data)
            post.tags.set(tags)

        return post


class PostListSerializer(PostSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="name",
    )
    author = ProfileListSerializer(
        many=False,
        read_only=True,
        source="author.profile",
    )

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "image",
            "content",
            "tags",
            "author",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class PostImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "image")
