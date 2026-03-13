from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Cart, CartItem
from products.models import Product
from accounts.models import Address

@login_required(login_url='accounts:login')
def cart_view(request):
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        cart = Cart.objects.create(user=request.user)
    
    items = cart.items.select_related('product')
    total_price = cart.get_total_price()
    
    context = {
        'cart': cart,
        'items': items,
        'total_price': total_price,
    }
    return render(request, 'cart/cart_view.html', context)

@login_required(login_url='accounts:login')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        cart = Cart.objects.create(user=request.user)
    
    # التحقق من المخزون
    if quantity > product.stock:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'message': 'الكمية المطلوبة غير متوفرة!'
            })
        messages.error(request, 'الكمية المطلوبة غير متوفرة!')
        return redirect('products:product_detail', slug=product.slug)
    
    # إضافة أو تحديث العنصر
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        item.quantity += quantity
        item.save()
    
    # Handle AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_count = cart.items.count()
        return JsonResponse({
            'success': True,
            'message': f'تمت إضافة {product.name} إلى السلة!',
            'cart_count': cart_count
        })
    
    messages.success(request, f'تمت إضافة {product.name} إلى السلة!')
    return redirect('cart:cart_view')

@login_required(login_url='accounts:login')
def remove_from_cart(request, item_id):
    try:
        cart = Cart.objects.get(user=request.user)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        item.delete()
        messages.success(request, 'تم إزالة العنصر من السلة!')
    except Cart.DoesNotExist:
        messages.error(request, 'السلة غير موجودة!')
    
    return redirect('cart:cart_view')

@login_required(login_url='accounts:login')
def update_cart_item(request, item_id):
    try:
        cart = Cart.objects.get(user=request.user)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity <= 0:
            item.delete()
            messages.success(request, 'تم إزالة العنصر من السلة!')
        elif quantity > item.product.stock:
            messages.error(request, 'الكمية المطلوبة غير متوفرة!')
        else:
            item.quantity = quantity
            item.save()
            messages.success(request, 'تم تحديث الكمية!')
    except Cart.DoesNotExist:
        messages.error(request, 'السلة غير موجودة!')
    
    return redirect('cart:cart_view')

@login_required(login_url='accounts:login')
def clear_cart(request):
    try:
        cart = Cart.objects.get(user=request.user)
        cart.items.all().delete()
        messages.success(request, 'تم تفريغ السلة!')
    except Cart.DoesNotExist:
        messages.error(request, 'السلة غير موجودة!')
    
    return redirect('cart:cart_view')

@login_required(login_url='accounts:login')
def checkout(request):
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        messages.error(request, 'السلة فارغة!')
        return redirect('products:product_list')
    
    if not cart.items.exists():
        messages.error(request, 'السلة فارغة!')
        return redirect('products:product_list')
    
    addresses = request.user.addresses.all()
    total_price = cart.get_total_price()
    
    context = {
        'cart': cart,
        'addresses': addresses,
        'total_price': total_price,
    }
    return render(request, 'cart/checkout.html', context)
