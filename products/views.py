from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import FilterSet, CharFilter, RangeFilter
from .models import Product, Category, SubCategory, ProductImage
from reviews.models import ProductReview

class ProductFilter(FilterSet):
    name = CharFilter(field_name='name', lookup_expr='icontains')
    price_range = RangeFilter(field_name='price')
    
    class Meta:
        model = Product
        fields = ['category', 'price']

def product_list(request):
    products = Product.objects.filter(status='active').select_related('category', 'seller').prefetch_related('images')
    
    # البحث
    query = request.GET.get('q', '')
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    
    # التصنيف
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # الترتيب
    sort = request.GET.get('sort', '-created_at')
    if sort in ['name', '-name', 'price', '-price', '-rating', '-created_at']:
        products = products.order_by(sort)
    
    # التصفية حسب السعر
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # الترقيم
    paginator = Paginator(products, 12)
    page = request.GET.get('page', 1)
    products = paginator.get_page(page)
    
    categories = Category.objects.all()
    context = {
        'products': products,
        'categories': categories,
        'query': query,
    }
    return render(request, 'products/product_list.html', context)

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    subcategories = category.subcategories.all()
    products = Product.objects.filter(category=category, status='active')
    
    # الترقيم
    paginator = Paginator(products, 12)
    page = request.GET.get('page', 1)
    products = paginator.get_page(page)
    
    context = {
        'category': category,
        'subcategories': subcategories,
        'products': products,
    }
    return render(request, 'products/category_detail.html', context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    
    # زيادة عدد مرات المشاهدة
    product.views += 1
    product.save()
    
    images = product.images.all()
    reviews = product.reviews.filter().select_related('user')
    related_products = Product.objects.filter(
        category=product.category, 
        status='active'
    ).exclude(id=product.id)[:5]
    
    # حساب المتوسط والتقييمات
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    context = {
        'product': product,
        'images': images,
        'reviews': reviews,
        'related_products': related_products,
        'avg_rating': avg_rating,
    }
    return render(request, 'products/product_detail.html', context)

def search_products(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(status='active')
    
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    
    paginator = Paginator(products, 12)
    page = request.GET.get('page', 1)
    products = paginator.get_page(page)
    
    context = {
        'products': products,
        'query': query,
    }
    return render(request, 'products/search_results.html', context)

def filter_products(request):
    products = Product.objects.filter(status='active').select_related('category')
    
    # الفلترة
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    category = request.GET.get('category')
    rating = request.GET.get('rating')
    
    if price_min:
        products = products.filter(price__gte=price_min)
    if price_max:
        products = products.filter(price__lte=price_max)
    if category:
        products = products.filter(category_id=category)
    if rating:
        products = products.filter(rating__gte=rating)
    
    context = {'products': products}
    return render(request, 'products/filtered_products.html', context)
