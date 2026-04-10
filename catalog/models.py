from django.conf import settings
from django.db import models


class Shop(models.Model):
    name = models.CharField(max_length=255, unique=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shops"
    )
    state = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=255)
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Parameter(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class ProductInfo(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="infos")
    shop = models.ForeignKey(
        Shop, on_delete=models.CASCADE, related_name="product_infos"
    )
    price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    article = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("product", "shop")

    def __str__(self):
        return f"{self.product} / {self.shop}"


class ProductParameter(models.Model):
    product_info = models.ForeignKey(
        ProductInfo, on_delete=models.CASCADE, related_name="product_parameters"
    )
    parameter = models.ForeignKey(
        Parameter, on_delete=models.CASCADE, related_name="product_parameters"
    )
    value = models.CharField(max_length=255)

    class Meta:
        unique_together = ("product_info", "parameter")

    def __str__(self):
        return f"{self.parameter}: {self.value}"
