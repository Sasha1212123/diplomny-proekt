from rest_framework import serializers

from catalog.serializers import ProductInfoListSerializer, ShopSerializer
from .models import Contact, Order, OrderItem


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = (
            "id",
            "city",
            "street",
            "house",
            "apartment",
            "phone",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_at")


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductInfoListSerializer(source="product_info", read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "product_info", "product", "quantity", "price", "total_price")
        read_only_fields = ("price", "total_price")

    total_price = serializers.SerializerMethodField()

    def get_total_price(self, obj):
        return str(obj.total_price)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    contact = ContactSerializer(read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "status",
            "contact",
            "created_at",
            "updated_at",
            "items",
            "total_amount",
        )

    def get_total_amount(self, obj):
        return str(obj.total_amount)


class SupplierOrderSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()
    contact = ContactSerializer(read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "status",
            "contact",
            "created_at",
            "updated_at",
            "items",
            "total_amount",
        )

    def get_items(self, obj):
        request = self.context["request"]
        items = obj.items.select_related(
            "product_info",
            "product_info__product",
            "product_info__product__category",
            "product_info__shop",
        ).prefetch_related("product_info__product_parameters__parameter")
        filtered = [
            item for item in items if item.product_info.shop.owner_id == request.user.id
        ]
        return OrderItemSerializer(filtered, many=True, context=self.context).data

    def get_total_amount(self, obj):
        request = self.context["request"]
        total = 0
        for item in obj.items.select_related("product_info__shop"):
            if item.product_info.shop.owner_id == request.user.id:
                total += item.total_price
        return str(total)
