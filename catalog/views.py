import yaml
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User
from .importers import import_price_list
from .models import ProductInfo, Shop
from .serializers import (
    ProductInfoDetailSerializer,
    ProductInfoListSerializer,
    ShopSerializer,
)


class ProductListView(generics.ListAPIView):
    serializer_class = ProductInfoListSerializer
    queryset = ProductInfo.objects.select_related(
        "product", "product__category", "shop"
    ).prefetch_related("product_parameters__parameter")

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(shop__state=True).order_by("product__name")


class ProductDetailView(generics.RetrieveAPIView):
    serializer_class = ProductInfoDetailSerializer
    queryset = ProductInfo.objects.select_related(
        "product", "product__category", "shop"
    ).prefetch_related("product_parameters__parameter")


class ProductImportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if (
            request.user.role not in {User.Role.SUPPLIER, User.Role.ADMIN}
            and not request.user.is_staff
        ):
            raise PermissionDenied("Only supplier or admin can import price lists.")

        upload = request.FILES.get("file")
        if upload is None:
            raise ValidationError({"file": "This field is required."})

        try:
            data = yaml.safe_load(upload.read()) or {}
        except yaml.YAMLError as exc:
            raise ValidationError({"file": f"Invalid YAML: {exc}"})

        import_price_list(data, request.user)
        return Response(
            {"detail": "Price list imported successfully."},
            status=status.HTTP_201_CREATED,
        )
