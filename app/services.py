import redis
from django.conf import settings
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from django.db import transaction

from app.models import Customer, Delivery, Order, OrderItem, Product, ProductCategory, VendorProfile


def get_redis_conn():
    url = getattr(settings, 'REDIS_URL', getattr(settings, 'CACHE_URL', None) or settings.CACHES['default']['LOCATION'])
    if url.startswith('redis://'):
        url = url.replace('redis://', '')
    host_port_db = url.split('/')[-1]
    host_port = url.split('/')[2]
    host, port = host_port.split(':')
    return redis.Redis(host=host, port=int(port), db=int(host_port_db))


def create_vendor_profile(user, store_name, contact_email, **extra_fields):
    return VendorProfile.objects.create(user=user, store_name=store_name, contact_email=contact_email, **extra_fields)


def update_vendor_profile(vendor_profile: VendorProfile, **data):
    for key, value in data.items():
        setattr(vendor_profile, key, value)
    vendor_profile.save()
    return vendor_profile


def create_product_category(name, description='', parent=None):
    return ProductCategory.objects.create(name=name, description=description, parent=parent)


def create_product(vendor, category, name, price, stock, description='', image=None):
    return Product.objects.create(
        vendor=vendor,
        category=category,
        name=name,
        price=price,
        stock=stock,
        description=description,
        image=image,
    )


def update_product(product: Product, **data):
    for key, value in data.items():
        setattr(product, key, value)
    product.save()
    return product


def create_customer(user, address='', location=None, phone_number=''):
    return Customer.objects.create(user=user, address=address, location=location, phone_number=phone_number)


def get_available_products():
    return Product.objects.filter(is_active=True, stock__gt=0)


def is_customer_eligible_for_delivery(vendor: VendorProfile, customer_location: Point) -> bool:
    if not vendor.delivery_area or not customer_location:
        return False
    return vendor.delivery_area.contains(customer_location)


@transaction.atomic
def create_order(customer, vendor, items):
    # items: list of dicts with 'product' and 'quantity'
    order_total = 0
    order = Order(customer=customer, vendor=vendor, status=Order.Status.PENDING, total_amount=0)
    order.save()
    try:
        for item in items:
            product = Product.objects.select_for_update().get(pk=item['product'].pk)
            quantity = item['quantity']
            # Use Redis for stock: Reduce DB load and race risk
            stock_key = f'product:{product.pk}:stock'
            conn = get_redis_conn()
            redis_stock = conn.get(stock_key)
            if redis_stock is not None:
                redis_stock = int(redis_stock)
                if redis_stock < quantity:
                    raise ValidationError(f"Insufficient stock for '{product.name}'")
                conn.decrby(stock_key, quantity)
                product.stock = redis_stock - quantity
            else:
                if product.stock < quantity:
                    raise ValidationError(f"Insufficient stock for '{product.name}'")
                product.stock -= quantity
                conn.set(stock_key, product.stock, ex=3600)
            product.save()
            price = product.price * quantity
            order_total += price
            OrderItem.objects.create(order=order, product=product, quantity=quantity, price=product.price)
        order.total_amount = order_total
        order.save()
    except Exception as e:
        transaction.set_rollback(True)
        raise e
    return order


@transaction.atomic
def update_order_status(order: Order, status: str):
    if status not in Order.Status.values:
        raise ValidationError('Invalid order status')
    order.status = status
    order.save()
    return order


def create_delivery(order, method, address=None, location=None):
    return Delivery.objects.create(order=order, method=method, address=address or '', location=location)


def vendor_sales_report(vendor_id, window='day'):
    from django.db.models import Sum
    from django.db.models.functions import TruncDay, TruncMonth

    qs = Order.objects.filter(vendor_id=vendor_id, status=Order.Status.COMPLETED)
    if window == 'day':
        qs = qs.annotate(period=TruncDay('created_at'))
    elif window == 'month':
        qs = qs.annotate(period=TruncMonth('created_at'))
    else:
        raise ValueError('Invalid window')
    return qs.values('period').annotate(total_sales=Sum('total_amount')).order_by('period')
