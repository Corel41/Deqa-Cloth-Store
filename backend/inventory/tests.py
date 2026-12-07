from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Brand, Colour, Size, Product, ProductVariation, StockMovement, UserProfile


class InventoryPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-password",
        )
        self.operator = get_user_model().objects.create_user(
            username="operator",
            password="test-password",
        )

    def test_superuser_profile_is_administrator(self):
        self.assertEqual(
            self.admin.profile.role,
            UserProfile.Role.ADMINISTRATOR,
        )

    def test_sales_operator_cannot_create_product(self):
        self.client.force_authenticate(self.operator)
        response = self.client.post(
            "/api/products/",
            {
                "name": "Shirt",
                "brand": 1,
                "buying_price": "500.00",
                "selling_price": "800.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_can_add_stock_and_history_is_recorded(self):
        brand = Brand.objects.create(name="Deqa Brand")
        size = Size.objects.create(name="M")
        colour = Colour.objects.create(name="Blue")
        product = Product.objects.create(
            name="Casual Shirt",
            brand=brand,
            buying_price="500",
            selling_price="800",
            created_by=self.admin,
        )
        variation = ProductVariation.objects.create(
            product=product,
            size=size,
            colour=colour,
            quantity=5,
        )
        self.client.force_authenticate(self.admin)

        response = self.client.post(
            f"/api/variations/{variation.id}/add_stock/",
            {"quantity": 3, "reason": "New delivery"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        variation.refresh_from_db()
        self.assertEqual(variation.quantity, 8)
        movement = StockMovement.objects.get(variation=variation)
        self.assertEqual(movement.previous_quantity, 5)
        self.assertEqual(movement.current_quantity, 8)
        self.assertEqual(movement.quantity_change, 3)

# Create your tests here.
