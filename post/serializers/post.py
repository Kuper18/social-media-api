from django.db.transaction import atomic
from rest_framework import serializers

from post.models import Post, Tag
from user_profile.serializers.profile import ProfileListSerializer


class TagNameField(serializers.CharField):
    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        return value.strip().lower()


class PostSerializer(serializers.ModelSerializer):
    tags_data = serializers.ListField(
        child=TagNameField(max_length=100),
        allow_empty=True,
        write_only=True,
        required=False,
    )
    tags = serializers.SlugRelatedField(
        read_only=True,
        many=True,
        slug_field="name",
    )

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "image",
            "content",
            "tags",
            "tags_data",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "image", "created_at", "updated_at")

    @staticmethod
    def _get_tag_instances(tags_data: list[str]) -> list[Tag]:
        tags = []

        for tag in tags_data:
            created_tag, _ = Tag.objects.get_or_create(name=tag)
            tags.append(created_tag)

        return tags

    @atomic
    def create(self, validated_data):
        tags_data = validated_data.pop("tags_data", None)
        post = Post.objects.create(**validated_data)

        if tags_data is not None:
            tags = self._get_tag_instances(tags_data)
            post.tags.set(tags)

        return post

    @atomic
    def update(self, instance, validated_data):
        tags_data = validated_data.pop("tags_data", None)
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
    comments_count = serializers.IntegerField(read_only=True)
    likes_count = serializers.IntegerField(read_only=True)
    is_liked = serializers.BooleanField(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "image",
            "content",
            "tags",
            "author",
            "comments_count",
            "likes_count",
            "is_liked",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class PostImageSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=True)

    class Meta:
        model = Post
        fields = ("id", "image")
