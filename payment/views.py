from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib import messages
import stripe
import json
from datetime import datetime

from orders.models import Order
from .models import Payment, PaymentLog, Transaction

stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
def payment_page(request, order_id):
    """صفحة الدفع الرئيسية"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    
    # تحقق من أن الطلب غير مدفوع
    if order.payment_status:
        messages.warning(request, 'تم دفع هذا الطلب بالفعل!')
        return redirect('order_detail', order_id=order_id)
    
    # حاول إيجاد دفع موجود
    payment = Payment.objects.filter(order=order).first()
    if not payment:
        payment = Payment.objects.create(
            order=order,
            user=request.user,
            amount=order.total_price + order.shipping_cost,
            currency='SAR',
            payment_method='stripe',
            transaction_id=f'TXN-{order.order_number}-{int(datetime.now().timestamp())}'
        )
    
    # إنشاء payment intent في Stripe
    if not payment.stripe_payment_intent:
        intent = payment.create_payment_intent()
        if not intent:
            messages.error(request, 'حدث خطأ في إنشاء العملية')
            return redirect('order_detail', order_id=order_id)
    
    context = {
        'order': order,
        'payment': payment,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
        'client_secret': payment.stripe_payment_intent,
    }
    
    return render(request, 'payment/payment_page.html', context)


@login_required
@require_POST
def create_payment_intent(request):
    """إنشاء payment intent عبر AJAX"""
    try:
        data = json.loads(request.body)
        order_id = data.get('order_id')
        
        order = get_object_or_404(Order, id=order_id, customer=request.user)
        
        # انشئ payment
        payment = Payment.objects.filter(order=order).first()
        if not payment:
            payment = Payment.objects.create(
                order=order,
                user=request.user,
                amount=order.total_price + order.shipping_cost,
                currency='SAR',
                payment_method='stripe',
                transaction_id=f'TXN-{order.order_number}-{int(datetime.now().timestamp())}'
            )
        
        # أعد clientSecret
        return JsonResponse({
            'clientSecret': payment.stripe_payment_intent
        })
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=400)


@login_required
@require_POST
def process_payment(request):
    """معالجة الدفع"""
    try:
        data = json.loads(request.body)
        order_id = data.get('order_id')
        payment_intent_id = data.get('payment_intent_id')
        
        order = get_object_or_404(Order, id=order_id, customer=request.user)
        payment = Payment.objects.get(order=order)
        
        # استرجع payment intent من Stripe
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if intent.status == 'succeeded':
            # الدفع نجح
            payment.status = 'succeeded'
            payment.stripe_charge_id = intent.id
            payment.paid_at = datetime.now()
            payment.save()
            
            # حدّث حالة الطلب
            order.payment_status = True
            order.status = 'processing'
            order.save()
            
            # سجّل العملية
            PaymentLog.objects.create(
                payment=payment,
                event_type='payment_succeeded',
                message='تم الدفع بنجاح',
                response_data={'intent_id': intent.id}
            )
            
            # أنشئ معاملة
            Transaction.objects.create(
                payment=payment,
                transaction_type='payment',
                amount=payment.amount,
                reference_id=intent.id,
                status='completed'
            )
            
            return JsonResponse({
                'success': True,
                'order_id': order_id,
                'message': 'تم الدفع بنجاح!'
            })
        else:
            # الدفع لم ينجح
            payment.status = 'failed'
            payment.save()
            
            PaymentLog.objects.create(
                payment=payment,
                event_type='payment_failed',
                message=f'فشل الدفع: {intent.status}',
                response_data={'status': intent.status}
            )
            
            return JsonResponse({
                'success': False,
                'message': 'فشل الدفع. حاول مرة أخرى.'
            }, status=400)
    
    except Exception as e:
        PaymentLog.objects.create(
            payment=payment,
            event_type='payment_error',
            message=str(e),
        )
        return JsonResponse({
            'success': False,
            'message': 'حدث خطأ'
        }, status=500)


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """webhook من Stripe"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return JsonResponse({'error': 'Invalid payload'}, status=400)
    except stripe.error.SignatureVerificationError:
        return JsonResponse({'error': 'Invalid signature'}, status=400)
    
    # معالجة الأحداث
    if event['type'] == 'payment_intent.succeeded':
        intent = event['data']['object']
        # معالجة الدفعة الناجحة
    
    elif event['type'] == 'payment_intent.payment_failed':
        intent = event['data']['object']
        # معالجة الدفعة الفاشلة
    
    return JsonResponse({'success': True})


@login_required
def payment_success(request, order_id):
    """صفحة النجاح"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    payment = Payment.objects.get(order=order)
    
    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'payment/payment_success.html', context)


@login_required
def payment_failed(request, order_id):
    """صفحة الفشل"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    payment = Payment.objects.get(order=order)
    
    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'payment/payment_failed.html', context)
