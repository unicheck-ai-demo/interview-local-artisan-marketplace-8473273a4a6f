import pytest
from django.contrib.auth import get_user_model

from app.models import Customer, ProductCategory
from app.services import create_order, create_product, create_vendor_profile


@pytest.mark.django_db
def test_create_vendor_product_service():
    user = get_user_model().objects.create_user(username='v', password='pw')
    vendor = create_vendor_profile(user, 'CraftLOFT', 'cloft@email.com')
    cat = ProductCategory.objects.create(name='Ceramics')
    product = create_product(vendor, cat, 'Bowl', 10, 20)
    assert product.vendor == vendor
    assert product.stock == 20


@pytest.mark.django_db
def test_create_order_service():
    user_v = get_user_model().objects.create_user(username='v2', password='pw')
    vendor = create_vendor_profile(user_v, 'CStore', 'cstore@email.com')
    cat = ProductCategory.objects.create(name='Woodwork')
    product = create_product(vendor, cat, 'Sculpture', 50, 3)
    user_c = get_user_model().objects.create_user(username='c2', password='pw')
    customer = Customer.objects.create(user=user_c)
    order = create_order(customer, vendor, [{'product': product, 'quantity': 2}])
    assert order.items.count() == 1
    product.refresh_from_db()
    assert product.stock == 1
