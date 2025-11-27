from django.contrib.auth import get_user_model
from rest_framework import serializers

from app.models import Customer, Delivery, Order, OrderItem, Product, ProductCategory, VendorProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ['id', 'username']


class VendorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = VendorProfile
        fields = [
            'id',
            'user',
            'store_name',
            'contact_email',
            'phone_number',
            'description',
            'profile_image',
            'delivery_area',
            'created_at',
            'updated_at',
        ]

    def create(self, validated_data):
        request = self.context.get('request')
        user = request.user if request else None
        return VendorProfile.objects.create(user=user, **validated_data)


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = ['id', 'name', 'description', 'parent']


class ProductSerializer(serializers.ModelSerializer):
    vendor = VendorProfileSerializer(read_only=True)
    category = ProductCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source='category', queryset=ProductCategory.objects.all(), write_only=True
    )

    class Meta:
        model = Product
        fields = [
            'id',
            'vendor',
            'category',
            'category_id',
            'name',
            'description',
            'image',
            'price',
            'stock',
            'is_active',
            'created_at',
            'updated_at',
        ]


class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Customer
        fields = ['id', 'user', 'address', 'location', 'phone_number', 'created_at', 'updated_at']


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(source='product', queryset=Product.objects.all(), write_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'quantity', 'price']


class OrderSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    vendor = VendorProfileSerializer(read_only=True)
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'customer', 'vendor', 'status', 'total_amount', 'items', 'created_at', 'updated_at']


class DeliverySerializer(serializers.ModelSerializer):
    order = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all())

    class Meta:
        model = Delivery
        fields = [
            'id',
            'order',
            'method',
            'address',
            'location',
            'is_eligible',
            'delivered_at',
            'created_at',
            'updated_at',
        ]
