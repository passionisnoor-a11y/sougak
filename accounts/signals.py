"""
Signals للأحداث التلقائية
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from orders.models import Order, Shipment
from payment.models import Payment
from .email_service import EmailService


@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    """إرسال رسالة ترحيب للمستخدم الجديد"""
    if created and instance.email:
        try:
            EmailService.send_welcome_email(instance)
        except Exception as e:
            print(f"خطأ في إرسال رسالة الترحيب: {str(e)}")


@receiver(post_save, sender=Order)
def send_order_confirmation(sender, instance, created, **kwargs):
    """إرسال تأكيد الطلب عند إنشائه"""
    if created and instance.customer.email:
        try:
            EmailService.send_order_confirmation(instance)
        except Exception as e:
            print(f"خطأ في إرسال تأكيد الطلب: {str(e)}")


@receiver(post_save, sender=Payment)
def send_payment_confirmation(sender, instance, created, **kwargs):
    """إرسال تأكيد الدفع عند نجاح الدفع"""
    if instance.status == 'succeeded' and instance.paid_at:
        try:
            EmailService.send_payment_confirmation(instance)
        except Exception as e:
            print(f"خطأ في إرسال تأكيد الدفع: {str(e)}")


@receiver(post_save, sender=Shipment)
def send_shipping_notification(sender, instance, created, **kwargs):
    """إرسال إشعار الشحن عند إنشاء شحنة"""
    if created:
        try:
            EmailService.send_shipping_notification(instance)
        except Exception as e:
            print(f"خطأ في إرسال إشعار الشحن: {str(e)}")
