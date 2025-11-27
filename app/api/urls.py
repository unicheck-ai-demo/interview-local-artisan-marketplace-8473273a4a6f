from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CustomerViewSet,
    DeliveryViewSet,
    HealthCheckView,
    OrderViewSet,
    ProductCategoryViewSet,
    ProductViewSet,
    VendorProfileViewSet,
)

router = DefaultRouter()
router.register(r'vendors', VendorProfileViewSet, basename='vendor')
router.register(r'categories', ProductCategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'deliveries', DeliveryViewSet, basename='delivery')

urlpatterns = [
    path('', include(router.urls)),
    path('health-check/', HealthCheckView.as_view(), name='health-check'),
]

app_name = 'api'
