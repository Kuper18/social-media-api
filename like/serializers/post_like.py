from rest_framework import serializers

from like.models import PostLike


class PostLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostLike
        fields = ("id", "post")
        read_only_fields = ("id",)

    def validate(self, attrs):
        user = self.context["request"].user
        post = attrs["post"]
        is_exist = PostLike.objects.filter(post=post, user=user).exists()

        if is_exist:
            raise serializers.ValidationError(
                "You have already liked this post."
            )

        return attrs

    def create(self, validated_data):
        like, _ = PostLike.objects.get_or_create(**validated_data)
        return like
