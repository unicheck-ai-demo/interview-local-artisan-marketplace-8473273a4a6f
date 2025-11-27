from django.urls import path

from .views_storefront import product_search, storefront_index, vendor_detail, vendor_list

urlpatterns = [
    path('', storefront_index, name='storefront-index'),
    path('vendors/', vendor_list, name='storefront-vendor-list'),
    path('vendors/<int:pk>/', vendor_detail, name='storefront-vendor-detail'),
    path('search/', product_search, name='storefront-product-search'),
]
