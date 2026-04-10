from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import PasswordResetToken, User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ("email", "password", "role")

    def create(self, validated_data):
        email = validated_data["email"]
        password = validated_data["password"]
        role = validated_data.get("role", User.Role.CUSTOMER)
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            role=role,
        )
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, validators=[validate_password])
