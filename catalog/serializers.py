from rest_framework import serializers

from .models import Category, Parameter, Product, ProductInfo, ProductParameter, Shop


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name")


class ParameterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parameter
        fields = ("id", "name")


class ProductParameterSerializer(serializers.ModelSerializer):
    parameter = ParameterSerializer(read_only=True)

    class Meta:
        model = ProductParameter
        fields = ("parameter", "value")


class ShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shop
        fields = ("id", "name", "state")


class ProductInfoListSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    category = serializers.CharField(source="product.category.name", read_only=True)
    shop = ShopSerializer(read_only=True)
    parameters = ProductParameterSerializer(
        source="product_parameters", many=True, read_only=True
    )

    class Meta:
        model = ProductInfo
        fields = (
            "id",
            "product_name",
            "category",
            "shop",
            "price",
            "quantity",
            "article",
            "parameters",
        )


class ProductInfoDetailSerializer(ProductInfoListSerializer):
    description = serializers.CharField(source="product.description", read_only=True)

    class Meta(ProductInfoListSerializer.Meta):
        fields = ProductInfoListSerializer.Meta.fields + ("description",)
