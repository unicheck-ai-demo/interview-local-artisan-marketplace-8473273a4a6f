import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from app.models import Product, ProductCategory, VendorProfile


@pytest.mark.django_db
@pytest.mark.xfail(strict=True)
def test_search_includes_matching_products(client):
    user = get_user_model().objects.create_user(username='vendor', password='pw')
    vendor = VendorProfile.objects.create(user=user, store_name='TestStore', contact_email='test@store.com')
    category = ProductCategory.objects.create(name='TestCat', description='')
    prod_match = Product.objects.create(vendor=vendor, category=category, name='Alpha Item', price=10.0, stock=5)
    prod_other = Product.objects.create(vendor=vendor, category=category, name='Beta Item', price=12.0, stock=3)

    # Searching for a keyword that is part of the product name
    url = reverse('storefront-product-search') + '?q=Alpha'
    response = client.get(url)
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Alpha Item' in content
    assert 'Beta Item' not in content
