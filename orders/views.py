from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import uuid
from .models import Order, OrderItem, Shipment
from cart.models import Cart
from accounts.models import Address
from products.models import Product

@login_required(login_url='accounts:login')
def orders_list(request):
    orders = Order.objects.filter(customer=request.user).prefetch_related('items')
    context = {'orders': orders}
    return render(request, 'orders/orders_list.html', context)

@login_required(login_url='accounts:login')
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    items = order.items.select_related('product')
    context = {
        'order': order,
        'items': items,
    }
    return render(request, 'orders/order_detail.html', context)

@login_required(login_url='accounts:login')
def create_order(request):
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        messages.error(request, 'السلة فارغة!')
        return redirect('cart:cart_view')
    
    if not cart.items.exists():
        messages.error(request, 'السلة فارغة!')
        return redirect('cart:cart_view')
    
    if request.method == 'POST':
        address_id = request.POST.get('address')
        payment_method = request.POST.get('payment_method')
        
        try:
            address = Address.objects.get(id=address_id, user=request.user)
        except Address.DoesNotExist:
            messages.error(request, 'العنوان غير صحيح!')
            return redirect('cart:checkout')
        
        # إنشاء الطلب
        total_price = cart.get_total_price()
        order = Order.objects.create(
            order_number=f'ORD-{uuid.uuid4().hex[:8].upper()}',
            customer=request.user,
            shipping_address=address,
            payment_method=payment_method,
            total_price=total_price,
        )
        
        # إضافة العناصر للطلب
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
                discount_price=item.product.discount_price,
            )
            # تقليل المخزون
            item.product.stock -= item.quantity
            item.product.save()
        
        # حذف السلة
        cart.items.all().delete()
        
        messages.success(request, 'تم إنشاء الطلب بنجاح!')
        return redirect('orders:detail', order_id=order.id)
    
    addresses = request.user.addresses.all()
    context = {
        'cart': cart,
        'addresses': addresses,
    }
    return render(request, 'orders/create_order.html', context)

@login_required(login_url='accounts:login')
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    
    if order.status in ['delivered', 'cancelled', 'refunded']:
        messages.error(request, 'لا يمكن إلغاء هذا الطلب!')
        return redirect('orders:detail', order_id=order.id)
    
    # إرجاع المخزون
    for item in order.items.all():
        item.product.stock += item.quantity
        item.product.save()
    
    order.status = 'cancelled'
    order.save()
    
    messages.success(request, 'تم إلغاء الطلب بنجاح!')
    return redirect('orders:detail', order_id=order.id)
