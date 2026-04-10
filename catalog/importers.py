from decimal import Decimal

from django.db import transaction

from .models import Category, Parameter, Product, ProductInfo, ProductParameter, Shop


@transaction.atomic
def import_price_list(data, owner):
    shop_data = data.get("shop")
    if isinstance(shop_data, dict):
        shop_name = shop_data.get("name") or shop_data.get("title") or "Imported shop"
    else:
        shop_name = shop_data or "Imported shop"

    shop, _ = Shop.objects.get_or_create(name=shop_name, defaults={"owner": owner})
    if shop.owner_id is None:
        shop.owner = owner
        shop.save(update_fields=["owner"])

    categories_by_key = {}
    for raw_category in data.get("categories", []):
        if isinstance(raw_category, dict):
            category_name = raw_category.get("name") or raw_category.get("title")
            category_key = raw_category.get("id") or category_name
        else:
            category_name = str(raw_category)
            category_key = category_name

        if not category_name:
            continue

        category, _ = Category.objects.get_or_create(name=category_name)
        categories_by_key[str(category_key)] = category
        categories_by_key[category_name] = category

    for raw_product in data.get("goods", []):
        if not isinstance(raw_product, dict):
            continue

        category_ref = raw_product.get("category") or raw_product.get("category_id")
        category = categories_by_key.get(str(category_ref))
        if category is None:
            category_name = (
                raw_product.get("category_name")
                or raw_product.get("group")
                or "Без категории"
            )
            category, _ = Category.objects.get_or_create(name=category_name)

        product_name = (
            raw_product.get("name")
            or raw_product.get("title")
            or raw_product.get("model")
            or "Unnamed product"
        )
        product, _ = Product.objects.get_or_create(
            name=product_name,
            category=category,
            defaults={"description": raw_product.get("description", "")},
        )
        if (
            raw_product.get("description")
            and product.description != raw_product["description"]
        ):
            product.description = raw_product["description"]
            product.save(update_fields=["description"])

        product_info, _ = ProductInfo.objects.update_or_create(
            product=product,
            shop=shop,
            defaults={
                "price": Decimal(str(raw_product.get("price", "0"))),
                "quantity": int(raw_product.get("quantity", 0)),
                "article": str(
                    raw_product.get("id") or raw_product.get("article") or ""
                ),
            },
        )

        parameters = raw_product.get("parameters") or {}
        if isinstance(parameters, list):
            parameter_items = []
            for item in parameters:
                if isinstance(item, dict):
                    parameter_items.extend(item.items())
        elif isinstance(parameters, dict):
            parameter_items = parameters.items()
        else:
            parameter_items = []

        for key, value in parameter_items:
            parameter, _ = Parameter.objects.get_or_create(name=str(key))
            ProductParameter.objects.update_or_create(
                product_info=product_info,
                parameter=parameter,
                defaults={"value": str(value)},
            )
