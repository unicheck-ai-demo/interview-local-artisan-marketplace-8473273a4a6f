from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from app.models import Product, VendorProfile


def storefront_index(request):
    products = Product.objects.filter(is_active=True, stock__gt=0).order_by('-created_at')[:12]
    vendors = VendorProfile.objects.all()[:8]
    context = {'products': products, 'vendors': vendors}
    return render(request, 'storefront/index.html', context)


def vendor_list(request):
    vendors = VendorProfile.objects.all()
    paginator = Paginator(vendors, 16)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)
    return render(request, 'storefront/vendor_list.html', {'vendors': page})


def vendor_detail(request, pk):
    vendor = get_object_or_404(VendorProfile, pk=pk)
    products = vendor.products.filter(is_active=True)
    return render(request, 'storefront/vendor_detail.html', {'vendor': vendor, 'products': products})


def product_search(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(is_active=True)
    if query:
        products = products.filter(name__icontains=query)
    paginator = Paginator(products, 16)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)
    return render(request, 'storefront/product_search.html', {'products': page, 'q': query})
