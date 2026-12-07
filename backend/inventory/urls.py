from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BrandViewSet,
    CsrfCookieView,
    ColourViewSet,
    CurrentUserView,
    LoginView,
    LogoutView,
    ProductViewSet,
    ProductVariationViewSet,
    SizeViewSet,
    StockMovementViewSet,
)

router = DefaultRouter()
router.register("brands", BrandViewSet)
router.register("sizes", SizeViewSet)
router.register("colours", ColourViewSet)
router.register("products", ProductViewSet, basename="product")
router.register("variations", ProductVariationViewSet)
router.register("stock-movements", StockMovementViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("auth/login/", LoginView.as_view()),
    path("auth/csrf/", CsrfCookieView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/me/", CurrentUserView.as_view()),
]
