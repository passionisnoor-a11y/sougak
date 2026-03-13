from django.shortcuts import render
from products.models import Product

def home(request):
    # الحصول على المنتجات المميزة
    featured_products = Product.objects.filter(
        status='active'
    ).order_by('-rating')[:8]
    
    context = {
        'featured_products': featured_products,
    }
    return render(request, 'index.html', context)
