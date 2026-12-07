from django.contrib import admin
from .models import Brand, Colour, Product, ProductVariation, Size, StockMovement, UserProfile


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "brand", "buying_price", "selling_price", "active"]
    list_filter = ["brand", "active"]
    search_fields = ["name", "brand__name"]


@admin.register(ProductVariation)
class ProductVariationAdmin(admin.ModelAdmin):
    list_display = ["product", "colour", "size", "quantity", "low_stock_threshold"]
    list_filter = ["colour", "size"]
    search_fields = ["product__name"]


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ["variation", "movement_type", "quantity_change", "created_by", "created_at"]
    list_filter = ["movement_type"]


admin.site.register(Size)
admin.site.register(Colour)
admin.site.register(UserProfile)

# Register your models here.
