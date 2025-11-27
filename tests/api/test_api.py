import pytest
from django.contrib.gis.geos import Point, Polygon
from django.urls import reverse
from rest_framework import status

from app.models import Product, ProductCategory, VendorProfile

pytestmark = pytest.mark.django_db


def test_vendor_profile_api(authenticated_api_client):
    client = authenticated_api_client
    url = reverse('api:vendor-list')
    data = {
        'store_name': 'ApiStore',
        'contact_email': 'api@vendor.com',
    }
    response = client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED
    assert VendorProfile.objects.count() == 1
    assert VendorProfile.objects.first().store_name == 'ApiStore'


def test_product_creation_api(authenticated_api_client, user):
    client = authenticated_api_client
    vendor = VendorProfile.objects.create(
        user=user,
        store_name='Seller',
        contact_email='seller@example.com',
        delivery_area=Polygon(((0, 0), (0, 2), (2, 2), (2, 0), (0, 0))),
    )
    category = ProductCategory.objects.create(name='Home', description='')
    url = reverse('api:product-list')
    data = {'name': 'Candle', 'category_id': category.id, 'price': 5.75, 'stock': 12}
    client.force_authenticate(user=user)
    response = client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED
    prod = Product.objects.get(name='Candle')
    assert prod.vendor == vendor
    assert prod.category == category


def test_vendor_delivery_eligibility(authenticated_api_client, user):
    client = authenticated_api_client
    # Polygon covering (0 0, 0 2, 2 2, 2 0, 0 0)
    vendor = VendorProfile.objects.create(
        user=user,
        store_name='Vendor1',
        contact_email='v1@email.com',
        delivery_area=Polygon(((0, 0), (0, 2), (2, 2), (2, 0), (0, 0))),
    )
    url = reverse('api:vendor-delivery-eligibility', args=[vendor.id])
    customer_location = Point(1, 1)
    data = {'location': customer_location.geojson}
    client.force_authenticate(user=user)
    resp = client.post(url, data, format='json')
    assert resp.status_code == 200
    assert resp.data['eligible']


def test_vendor_sales_report(authenticated_api_client, user):
    client = authenticated_api_client
    vendor = VendorProfile.objects.create(user=user, store_name='SRVendor', contact_email='s@r.com')
    url = reverse('api:vendor-sales-report', args=[vendor.id])
    resp = client.get(url)
    assert resp.status_code == 200
    assert 'report' in resp.data
