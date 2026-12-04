from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from user.models import EmailConfirmationToken
from user.tasks import send_confirmation_email


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "email",
            "is_verified",
            "first_name",
            "last_name",
            "password",
        )
        read_only_fields = ("id", "is_staff", "is_verified")

        extra_kwargs = {
            "password": {
                "write_only": True,
                "style": {"input_type": "password"},
                "min_length": 8,
            }
        }

    def create(self, validated_data):
        return get_user_model().objects.create_user(**validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        email = validated_data.get("email", instance.email)

        is_changed_email = email != instance.email

        if is_changed_email:
            validated_data["is_verified"] = False

        user = super().update(instance, validated_data)

        if is_changed_email:
            token = EmailConfirmationToken.generate_token(user)
            send_confirmation_email.delay_on_commit(
                user_email=user.email,
                user_first_name=user.first_name,
                token_id=token.pk,
            )

        if password:
            user.set_password(password)
            user.save(update_fields=["password"])

        return user
