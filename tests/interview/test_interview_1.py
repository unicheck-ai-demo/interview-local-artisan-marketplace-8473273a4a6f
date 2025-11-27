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
    prod_match = Product.objects.create(
        vendor=vendor, category=category, name='Alpha Item', description='Special item', price=10.0, stock=5
    )
    prod_other = Product.objects.create(
        vendor=vendor, category=category, name='Beta Item', description='Other item', price=12.0, stock=3
    )

    # Searching with exact uppercase keyword
    url = reverse('storefront-product-search') + '?q=Alpha'
    response = client.get(url)
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Alpha Item' in content
    assert 'Beta Item' not in content

    # Searching with lowercase keyword should also match
    url_lower = reverse('storefront-product-search') + '?q=alpha'
    response_lower = client.get(url_lower)
    assert response_lower.status_code == 200
    content_lower = response_lower.content.decode()
    assert 'Alpha Item' in content_lower
    assert 'Beta Item' not in content_lower


@pytest.mark.django_db
@pytest.mark.xfail(strict=True)
def test_search_by_description_matches_products(client):
    user = get_user_model().objects.create_user(username='vendor2', password='pw')
    vendor = VendorProfile.objects.create(user=user, store_name='DescStore', contact_email='desc@store.com')
    category = ProductCategory.objects.create(name='DescCat', description='')
    prod_desc = Product.objects.create(
        vendor=vendor, category=category, name='Gamma Item', description='This is a foo special', price=8.0, stock=4
    )
    prod_other = Product.objects.create(
        vendor=vendor, category=category, name='Delta Item', description='Nothing here', price=9.0, stock=2
    )

    url = reverse('storefront-product-search') + '?q=foo'
    response = client.get(url)
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Gamma Item' in content
    assert 'Delta Item' not in content
