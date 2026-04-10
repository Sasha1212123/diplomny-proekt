from django.urls import path
from .views import (
    LoginView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    ProductDetailView as ApiProductDetailView,
    ProductImportView,
    ProductListView as ApiProductListView,
    RegisterView,
)
from orders.views import (
    BasketItemDeleteView,
    BasketItemUpsertView,
    BasketView,
    ContactDetailView,
    ContactListView,
    OrderConfirmView,
    OrderDetailView,
    OrderListView,
    OrderStatusUpdateView,
    SupplierOrderListView,
    SupplierShopStateView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path(
        "auth/password-reset/request/",
        PasswordResetRequestView.as_view(),
        name="password-reset-request",
    ),
    path(
        "auth/password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
    path("products/", ApiProductListView.as_view(), name="product-list"),
    path("products/<int:pk>/", ApiProductDetailView.as_view(), name="product-detail"),
    path("import/", ProductImportView.as_view(), name="product-import"),
    path("basket/", BasketView.as_view(), name="basket"),
    path("basket/items/", BasketItemUpsertView.as_view(), name="basket-item-upsert"),
    path(
        "basket/items/<int:pk>/",
        BasketItemDeleteView.as_view(),
        name="basket-item-delete",
    ),
    path("contacts/", ContactListView.as_view(), name="contact-list"),
    path("contacts/<int:pk>/", ContactDetailView.as_view(), name="contact-detail"),
    path("orders/confirm/", OrderConfirmView.as_view(), name="order-confirm"),
    path("orders/", OrderListView.as_view(), name="order-list"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path(
        "orders/<int:pk>/status/",
        OrderStatusUpdateView.as_view(),
        name="order-status-update",
    ),
    path("supplier/orders/", SupplierOrderListView.as_view(), name="supplier-orders"),
    path(
        "supplier/shop/state/",
        SupplierShopStateView.as_view(),
        name="supplier-shop-state",
    ),
]
