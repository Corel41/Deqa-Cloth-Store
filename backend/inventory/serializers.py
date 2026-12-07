from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Brand, Colour, Product, ProductVariation, Size, StockMovement, UserProfile


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]


class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ["id", "name"]
        read_only_fields = ["id"]


class ColourSerializer(serializers.ModelSerializer):
    class Meta:
        model = Colour
        fields = ["id", "name"]
        read_only_fields = ["id"]


class ProductVariationSerializer(serializers.ModelSerializer):
    size_name = serializers.CharField(source="size.name", read_only=True)
    colour_name = serializers.CharField(source="colour.name", read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = ProductVariation
        fields = [
            "id",
            "product",
            "size",
            "size_name",
            "colour",
            "colour_name",
            "quantity",
            "low_stock_threshold",
            "is_low_stock",
        ]
        read_only_fields = ["id", "quantity", "is_low_stock"]


class ProductSerializer(serializers.ModelSerializer):
    brand_name = serializers.CharField(source="brand.name", read_only=True)
    variations = ProductVariationSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "brand",
            "brand_name",
            "photograph",
            "buying_price",
            "selling_price",
            "active",
            "variations",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_selling_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Selling price cannot be negative.")
        return value

    def validate_buying_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Buying price cannot be negative.")
        return value


class StockMovementSerializer(serializers.ModelSerializer):
    variation_name = serializers.CharField(source="variation.__str__", read_only=True)
    created_by_name = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "variation",
            "variation_name",
            "movement_type",
            "quantity_change",
            "previous_quantity",
            "current_quantity",
            "reason",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "quantity_change",
            "previous_quantity",
            "current_quantity",
            "created_by",
            "created_at",
        ]


class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "first_name", "last_name", "email", "is_staff", "role"]

    def get_role(self, obj):
        profile = getattr(obj, "profile", None)
        if obj.is_superuser:
            return UserProfile.Role.ADMINISTRATOR
        return profile.role if profile else UserProfile.Role.SALES_OPERATOR
