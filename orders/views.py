import logging
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import ProductInfo, Shop
from catalog.serializers import ShopSerializer
from users.models import User
from .models import Contact, Order, OrderItem
from .serializers import ContactSerializer, OrderSerializer, SupplierOrderSerializer

logger = logging.getLogger(__name__)


def get_or_create_basket(user):
    basket, _ = Order.objects.get_or_create(user=user, status=Order.Status.BASKET)
    return basket


def send_order_notifications(order: Order):
    customer_email = order.user.email
    admin_emails = [email for _, email in settings.ADMINS] or ["admin@example.com"]

    items_lines = [
        f"{item.product_info.product.name} x{item.quantity} = {item.total_price}"
        for item in order.items.select_related("product_info__product")
    ]

    body = "Заказ №%s\n\n%s\n\nИтого: %s" % (
        order.pk,
        "\n".join(items_lines),
        order.total_amount,
    )

    try:
        send_mail(
            subject=f"Подтверждение заказа №{order.pk}",
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer_email],
            fail_silently=False,
        )

        send_mail(
            subject=f"Новый заказ №{order.pk} для исполнения",
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=admin_emails,
            fail_silently=False,
        )

    except Exception as e:
        logger.error(f"Email sending failed for order {order.pk}: {e}")


class BasketView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        basket = get_or_create_basket(request.user)
        serializer = OrderSerializer(basket)
        return Response(serializer.data)


class BasketItemUpsertView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        product_info_id = request.data.get("product_info_id")
        quantity = int(request.data.get("quantity", 1))
        if quantity <= 0:
            raise ValidationError({"quantity": "Quantity must be greater than zero."})

        product_info = get_object_or_404(
            ProductInfo.objects.select_related("shop"), pk=product_info_id
        )
        if not product_info.shop.state:
            raise ValidationError({"product_info_id": "Shop is closed for orders."})
        if product_info.quantity < quantity:
            raise ValidationError({"quantity": "Not enough stock."})

        basket = get_or_create_basket(request.user)
        item, created = OrderItem.objects.get_or_create(
            order=basket,
            product_info=product_info,
            defaults={"quantity": quantity, "price": product_info.price},
        )
        if not created:
            item.quantity += quantity
            item.price = product_info.price
            item.save(update_fields=["quantity", "price"])
        serializer = OrderSerializer(basket)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class BasketItemDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        basket = get_or_create_basket(request.user)
        item = get_object_or_404(OrderItem, pk=pk, order=basket)
        item.delete()
        return Response(
            {"detail": "Item deleted from basket."}, status=status.HTTP_204_NO_CONTENT
        )


class ContactListView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ContactSerializer

    def get_queryset(self):
        return Contact.objects.filter(user=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ContactDetailView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ContactSerializer

    def get_queryset(self):
        return Contact.objects.filter(user=self.request.user)


class OrderConfirmView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        basket = get_or_create_basket(request.user)
        if not basket.items.exists():
            raise ValidationError({"basket": "Basket is empty."})

        contact_id = request.data.get("contact_id")
        if contact_id is None:
            raise ValidationError({"contact_id": "This field is required."})

        contact = get_object_or_404(Contact, pk=contact_id, user=request.user)

        for item in basket.items.select_related("product_info__shop"):
            if item.product_info.quantity < item.quantity:
                raise ValidationError(
                    {
                        "quantity": f"Not enough stock for {item.product_info.product.name}."
                    }
                )

        for item in basket.items.select_related("product_info"):
            item.product_info.quantity -= item.quantity
            item.product_info.save(update_fields=["quantity"])

        basket.contact = contact
        basket.status = Order.Status.NEW
        basket.save(update_fields=["contact", "status", "updated_at"])

        transaction.on_commit(lambda: send_order_notifications(basket))
        return Response(OrderSerializer(basket).data, status=status.HTTP_200_OK)


class OrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .exclude(status=Order.Status.BASKET)
            .select_related("contact")
            .prefetch_related(
                "items__product_info__product",
                "items__product_info__shop",
                "items__product_info__product_parameters__parameter",
            )
        )


class OrderDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .select_related("contact")
            .prefetch_related(
                "items__product_info__product",
                "items__product_info__shop",
                "items__product_info__product_parameters__parameter",
            )
        )


class OrderStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        if (
            request.user.role not in {User.Role.SUPPLIER, User.Role.ADMIN}
            and not request.user.is_staff
        ):
            raise PermissionDenied("Only supplier or admin can update order status.")

        order = get_object_or_404(Order, pk=pk)
        status_value = request.data.get("status")
        allowed = {
            choice
            for choice, _ in Order.Status.choices
            if choice != Order.Status.BASKET
        }
        if status_value not in allowed:
            raise ValidationError({"status": "Invalid status."})
        order.status = status_value
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)


class SupplierOrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = SupplierOrderSerializer

    def get_queryset(self):
        if (
            self.request.user.role not in {User.Role.SUPPLIER, User.Role.ADMIN}
            and not self.request.user.is_staff
        ):
            raise PermissionDenied("Only supplier or admin can view supplier orders.")
        base = (
            Order.objects.exclude(status=Order.Status.BASKET)
            .select_related("contact")
            .prefetch_related(
                "items__product_info__product",
                "items__product_info__shop",
                "items__product_info__product_parameters__parameter",
            )
        )
        if self.request.user.is_staff or self.request.user.role == User.Role.ADMIN:
            return base.distinct()
        return base.filter(
            items__product_info__shop__owner=self.request.user
        ).distinct()


class SupplierShopStateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        if (
            request.user.role not in {User.Role.SUPPLIER, User.Role.ADMIN}
            and not request.user.is_staff
        ):
            raise PermissionDenied("Only supplier or admin can update shop state.")

        shop_id = request.data.get("shop_id")
        state = request.data.get("state")
        if shop_id is None:
            raise ValidationError({"shop_id": "This field is required."})
        if request.user.is_staff or request.user.role == User.Role.ADMIN:
            shop = get_object_or_404(Shop, pk=shop_id)
        else:
            shop = get_object_or_404(Shop, pk=shop_id, owner=request.user)
        if isinstance(state, str):
            state = state.lower() in {"1", "true", "yes", "on"}
        else:
            state = bool(state)
        shop.state = state
        shop.save(update_fields=["state"])
        return Response(ShopSerializer(shop).data)
