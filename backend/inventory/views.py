from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db import transaction
from django.db.models import F
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Brand, Colour, Product, ProductVariation, Size, StockMovement
from .permissions import IsAdministratorForMutations
from .serializers import (
    BrandSerializer,
    ColourSerializer,
    ProductSerializer,
    ProductVariationSerializer,
    SizeSerializer,
    StockMovementSerializer,
    UserSerializer,
)


class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [IsAuthenticated, IsAdministratorForMutations]
    search_fields = ["name"]


class SizeViewSet(viewsets.ModelViewSet):
    queryset = Size.objects.all()
    serializer_class = SizeSerializer
    permission_classes = [IsAuthenticated, IsAdministratorForMutations]
    search_fields = ["name"]


class ColourViewSet(viewsets.ModelViewSet):
    queryset = Colour.objects.all()
    serializer_class = ColourSerializer
    permission_classes = [IsAuthenticated, IsAdministratorForMutations]
    search_fields = ["name"]


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, IsAdministratorForMutations]
    search_fields = ["name", "brand__name", "variations__size__name", "variations__colour__name"]

    def get_queryset(self):
        queryset = Product.objects.select_related("brand", "created_by").prefetch_related(
            "variations__size",
            "variations__colour",
        )
        low_stock = self.request.query_params.get("low_stock")
        if low_stock and low_stock.lower() in {"true", "1"}:
            queryset = queryset.filter(variations__quantity__lte=F("variations__low_stock_threshold"))
        return queryset.distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ProductVariationViewSet(viewsets.ModelViewSet):
    queryset = ProductVariation.objects.select_related("product", "size", "colour")
    serializer_class = ProductVariationSerializer
    permission_classes = [IsAuthenticated, IsAdministratorForMutations]
    search_fields = [
        "product__name",
        "product__brand__name",
        "size__name",
        "colour__name",
    ]

    def perform_create(self, serializer):
        serializer.save(quantity=0)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsAdministratorForMutations])
    def add_stock(self, request, pk=None):
        try:
            quantity = int(request.data.get("quantity", 0))
        except (TypeError, ValueError):
            return Response({"quantity": "A whole-number quantity is required."}, status=status.HTTP_400_BAD_REQUEST)
        if quantity <= 0:
            return Response({"quantity": "Quantity must be greater than zero."}, status=status.HTTP_400_BAD_REQUEST)

        reason = str(request.data.get("reason", "")).strip()
        with transaction.atomic():
            locked = ProductVariation.objects.select_for_update().select_related(
                "product", "size", "colour"
            ).get(pk=pk)
            previous = locked.quantity
            locked.quantity = previous + quantity
            locked.save(update_fields=["quantity"])
            movement = StockMovement.objects.create(
                variation=locked,
                movement_type=StockMovement.MovementType.STOCK_ADDITION,
                quantity_change=quantity,
                previous_quantity=previous,
                current_quantity=locked.quantity,
                reason=reason,
                created_by=request.user,
            )
        return Response(
            {
                "variation": ProductVariationSerializer(locked).data,
                "movement": StockMovementSerializer(movement).data,
            }
        )


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.select_related(
        "variation",
        "variation__product",
        "variation__size",
        "variation__colour",
        "created_by",
    )
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated, IsAdministratorForMutations]
    filterset_fields = ["variation", "movement_type", "created_by"]


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        user = authenticate(
            request,
            username=request.data.get("username", ""),
            password=request.data.get("password", ""),
        )
        if user is None:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        login(request, user)
        return Response(UserSerializer(user).data)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfCookieView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(status=status.HTTP_204_NO_CONTENT)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
