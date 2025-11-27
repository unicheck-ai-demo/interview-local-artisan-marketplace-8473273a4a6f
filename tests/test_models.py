import pytest
from django.contrib.auth import get_user_model

from app.models import Customer, Order, OrderItem, Product, ProductCategory, VendorProfile


@pytest.mark.django_db
def test_vendor_profile_fields():
    user = get_user_model().objects.create_user(username='vendor', password='pw')
    vendor = VendorProfile.objects.create(user=user, store_name='Crafty', contact_email='c@email.com')
    assert vendor.store_name == 'Crafty'
    assert vendor.contact_email == 'c@email.com'


@pytest.mark.django_db
def test_product_and_category():
    cat = ProductCategory.objects.create(name='Textiles')
    user = get_user_model().objects.create_user(username='seller', password='a')
    vendor = VendorProfile.objects.create(user=user, store_name='Textiles4U', contact_email='t4u@email.com')
    product = Product.objects.create(vendor=vendor, category=cat, name='Shawl', price=25, stock=5)
    assert product.category == cat
    assert product.vendor == vendor


@pytest.mark.django_db
def test_order_items_relationship():
    cat = ProductCategory.objects.create(name='Jewelry')
    user_v = get_user_model().objects.create_user(username='v', password='v')
    vendor = VendorProfile.objects.create(user=user_v, store_name='V', contact_email='v@em.com')
    product = Product.objects.create(vendor=vendor, category=cat, name='Ring', price=30, stock=2)
    user_c = get_user_model().objects.create_user(username='c', password='c')
    customer = Customer.objects.create(user=user_c)
    order = Order.objects.create(customer=customer, vendor=vendor, status=Order.Status.PENDING, total_amount=0)
    item = OrderItem.objects.create(order=order, product=product, quantity=1, price=30)
    assert order.items.count() == 1
    assert item.price == 30
