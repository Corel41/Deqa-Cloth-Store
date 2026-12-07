from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import CheckConstraint, Q


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Size(models.Model):
    name = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Colour(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="products")
    photograph = models.ImageField(upload_to="products/", blank=True, null=True)
    buying_price = models.DecimalField(max_digits=12, decimal_places=2)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2)
    active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_products",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("name", "brand")
        constraints = [
            CheckConstraint(
                condition=Q(buying_price__gte=Decimal("0")),
                name="product_buying_price_non_negative",
            ),
            CheckConstraint(
                condition=Q(selling_price__gte=Decimal("0")),
                name="product_selling_price_non_negative",
            ),
        ]

    def __str__(self):
        return f"{self.name} - {self.brand.name}"


class ProductVariation(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variations")
    size = models.ForeignKey(Size, on_delete=models.PROTECT)
    colour = models.ForeignKey(Colour, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)

    class Meta:
        ordering = ["product__name", "size__name", "colour__name"]
        unique_together = ("product", "size", "colour")
        constraints = [
            CheckConstraint(
                condition=Q(quantity__gte=0),
                name="variation_quantity_non_negative",
            ),
        ]

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold

    def __str__(self):
        return f"{self.product.name} / {self.colour.name} / {self.size.name}"


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        STOCK_ADDITION = "stock_addition", "Stock addition"
        SALE = "sale", "Sale"
        ADJUSTMENT = "adjustment", "Stock adjustment"
        REFUND = "refund", "Refund"

    variation = models.ForeignKey(
        ProductVariation,
        on_delete=models.PROTECT,
        related_name="movements",
    )
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    quantity_change = models.IntegerField()
    previous_quantity = models.PositiveIntegerField()
    current_quantity = models.PositiveIntegerField()
    reason = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="stock_movements",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.variation} {self.quantity_change:+d}"


class UserProfile(models.Model):
    class Role(models.TextChoices):
        ADMINISTRATOR = "administrator", "Administrator"
        SALES_OPERATOR = "sales_operator", "Sales Operator"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.SALES_OPERATOR,
    )

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

# Create your models here.
