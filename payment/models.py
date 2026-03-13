from django.db import models
from django.contrib.auth.models import User
from orders.models import Order
import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


class Payment(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'قيد الانتظار'),
        ('succeeded', 'نجحت'),
        ('failed', 'فشلت'),
        ('cancelled', 'ملغاة'),
        ('refunded', 'استرجعت'),
    ]
    
    PAYMENT_METHOD = [
        ('stripe', 'Stripe'),
        ('paypal', 'PayPal'),
        ('cod', 'الدفع عند الاستلام'),
        ('bank_transfer', 'تحويل بنكي'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # معلومات الدفع
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='SAR')
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    
    # بيانات Stripe
    stripe_payment_intent = models.CharField(max_length=255, blank=True, null=True)
    stripe_charge_id = models.CharField(max_length=255, blank=True, null=True)
    
    # بيانات العملية
    transaction_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    
    # معلومات إضافية
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'دفع'
        verbose_name_plural = 'الدفعات'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'دفع {self.amount} {self.currency} - الطلب #{self.order.order_number}'
    
    def create_payment_intent(self):
        """إنشاء payment intent في Stripe"""
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(self.amount * 100),  # المبلغ بالـ cents
                currency=self.currency.lower(),
                metadata={
                    'order_id': self.order.order_number,
                    'user_id': self.user.id,
                    'payment_id': self.id,
                }
            )
            self.stripe_payment_intent = intent.id
            self.save()
            return intent
        except stripe.error.StripeError as e:
            self.notes = f'خطأ في إنشاء intent: {str(e)}'
            self.save()
            return None


class PaymentLog(models.Model):
    """سجل العمليات والأخطاء"""
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='logs')
    event_type = models.CharField(max_length=100)
    message = models.TextField()
    response_data = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'سجل الدفع'
        verbose_name_plural = 'سجلات الدفع'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.payment.id} - {self.event_type}'


class Transaction(models.Model):
    """تتبع جميع العمليات المالية"""
    TRANSACTION_TYPE = [
        ('payment', 'دفع'),
        ('refund', 'استرجاع'),
        ('adjustment', 'تعديل'),
    ]
    
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=50, choices=TRANSACTION_TYPE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reference_id = models.CharField(max_length=255)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'عملية مالية'
        verbose_name_plural = 'العمليات المالية'
    
    def __str__(self):
        return f'{self.transaction_type} - {self.amount} {self.payment.currency}'
