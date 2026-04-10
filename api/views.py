import uuid

from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from django.shortcuts import get_object_or_404

from catalog.models import ProductInfo
from catalog.serializers import ProductInfoDetailSerializer, ProductInfoListSerializer
from catalog.views import ProductImportView as _ProductImportView
from users.models import PasswordResetToken, User
from users.serializers import (
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        send_mail(
            subject="Регистрация завершена",
            message=f"Здравствуйте, {user.username}! Регистрация успешно завершена.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return Response(
            {"token": token.key, "user_id": user.id, "email": user.email},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        identifier = request.data.get("email") or request.data.get("username")
        password = request.data.get("password")
        if not identifier or not password:
            raise ValidationError(
                {"detail": "email/username and password are required."}
            )
        user = authenticate(username=identifier, password=password)
        if user is None:
            raise ValidationError({"detail": "Invalid credentials."})
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user_id": user.id, "email": user.email})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = User.objects.get(email=serializer.validated_data["email"])
        except User.DoesNotExist:
            return Response(
                {"detail": "If the email exists, a reset message has been sent."}
            )

        token = PasswordResetToken.objects.create(user=user, token=uuid.uuid4().hex)
        send_mail(
            subject="Сброс пароля",
            message=f"Токен для сброса пароля: {token.token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return Response({"detail": "Password reset token sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_value = serializer.validated_data["token"]
        try:
            token = PasswordResetToken.objects.select_related("user").get(
                token=token_value, is_used=False
            )
        except PasswordResetToken.DoesNotExist:
            raise ValidationError({"token": "Invalid token."})
        if token.is_expired():
            raise ValidationError({"token": "Token expired."})

        token.user.set_password(serializer.validated_data["password"])
        token.user.save(update_fields=["password"])
        token.is_used = True
        token.save(update_fields=["is_used"])
        return Response({"detail": "Password updated."})


class ProductListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = (
            ProductInfo.objects.select_related("product", "product__category", "shop")
            .prefetch_related("product_parameters__parameter")
            .filter(shop__state=True)
        )
        serializer = ProductInfoListSerializer(queryset, many=True)
        return Response(serializer.data)


class ProductDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        product = get_object_or_404(
            ProductInfo.objects.select_related(
                "product", "product__category", "shop"
            ).prefetch_related("product_parameters__parameter"),
            pk=pk,
        )
        serializer = ProductInfoDetailSerializer(product)
        return Response(serializer.data)


class ProductImportView(_ProductImportView):
    pass
