import pytest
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
    vendor = VendorProfile.objects.create(user=user, store_name='Seller', contact_email='seller@example.com')
    category = ProductCategory.objects.create(name='Home', description='')
    url = reverse('api:product-list')
    data = {'name': 'Candle', 'category_id': category.id, 'price': 5.75, 'stock': 12}
    client.force_authenticate(user=user)
    response = client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED
    prod = Product.objects.get(name='Candle')
    assert prod.vendor == vendor
    assert prod.category == category
