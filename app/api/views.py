from django.contrib.gis.geos import GEOSGeometry
from django.db import DatabaseError, connection
from django.shortcuts import get_object_or_404
from rest_framework import decorators, status, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from app.api.serializers import (
    CustomerSerializer,
    DeliverySerializer,
    OrderSerializer,
    ProductCategorySerializer,
    ProductSerializer,
    VendorProfileSerializer,
)
from app.models import Customer, Delivery, Order, Product, ProductCategory, VendorProfile
from app.services import (
    create_order,
    is_customer_eligible_for_delivery,
    vendor_sales_report,
)


class HealthCheckView(APIView):
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT PostGIS_Full_Version();')
                cursor.fetchone()
        except DatabaseError as e:
            return Response({'status': 'error', 'db': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'status': 'ok'}, status=status.HTTP_200_OK)


class VendorProfileViewSet(viewsets.ModelViewSet):
    queryset = VendorProfile.objects.all()
    serializer_class = VendorProfileSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    @decorators.action(
        detail=True, methods=['post'], url_path='delivery-eligibility', permission_classes=[IsAuthenticatedOrReadOnly]
    )
    def delivery_eligibility(self, request, pk=None):
        vendor = self.get_object()
        data = request.data
        location = data.get('location')
        if not location:
            return Response({'eligible': False, 'detail': 'Location required (GeoJSON or [x,y])'}, status=400)
        try:
            if isinstance(location, str):
                point = GEOSGeometry(location)
            else:
                point = GEOSGeometry(f'POINT({location[0]} {location[1]})', srid=4326)
        except Exception:
            return Response({'eligible': False, 'detail': 'Invalid location geometry'}, status=400)
        eligible = is_customer_eligible_for_delivery(vendor, point)
        return Response({'eligible': eligible})

    @decorators.action(
        detail=True, methods=['get'], url_path='sales-report', permission_classes=[IsAuthenticatedOrReadOnly]
    )
    def sales_report(self, request, pk=None):
        vendor = self.get_object()
        window = request.query_params.get('window', 'day')
        qs = vendor_sales_report(vendor.id, window=window)
        data = [{'period': row['period'], 'total_sales': row['total_sales']} for row in qs]
        return Response({'vendor_id': vendor.id, 'window': window, 'report': data})


class ProductCategoryViewSet(viewsets.ModelViewSet):
    queryset = ProductCategory.objects.all()
    serializer_class = ProductCategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('vendor', 'category').all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        vendor = getattr(self.request.user, 'vendor_profile', None)
        serializer.save(vendor=vendor)


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related('items__product').select_related('customer', 'vendor').all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        customer = self.request.user.customer_profile
        vendor = VendorProfile.objects.get(pk=self.request.data['vendor_id'])
        items_data = self.request.data.get('items', [])
        items = [
            {'product': get_object_or_404(Product, pk=d['product_id']), 'quantity': d['quantity']} for d in items_data
        ]
        order = create_order(customer, vendor, items)
        serializer.instance = order


class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = Delivery.objects.all()
    serializer_class = DeliverySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
