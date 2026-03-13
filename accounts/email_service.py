"""
نظام البريد الإلكتروني - نوش إكسبريس
يتولى إرسال رسائل البريد المختلفة
"""

from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags


class EmailService:
    """خدمة البريد الإلكتروني"""
    
    @staticmethod
    def send_order_confirmation(order):
        """إرسال رسالة تأكيد الطلب"""
        subject = f'تأكيد الطلب #{order.order_number}'
        customer = order.customer
        
        context = {
            'customer_name': customer.first_name or customer.username,
            'order_number': order.order_number,
            'order_date': order.created_at.strftime('%d-%m-%Y'),
            'total_price': order.total_price,
            'shipping_cost': order.shipping_cost,
            'total': order.total_price + order.shipping_cost,
            'items': order.items.all(),
        }
        
        html_message = render_to_string(
            'emails/order_confirmation.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_payment_confirmation(payment):
        """إرسال رسالة تأكيد الدفع"""
        subject = f'تأكيد الدفع بنجاح - الطلب #{payment.order.order_number}'
        customer = payment.user
        
        context = {
            'customer_name': customer.first_name or customer.username,
            'order_number': payment.order.order_number,
            'amount': payment.amount,
            'currency': payment.currency,
            'payment_date': payment.paid_at.strftime('%d-%m-%Y %H:%M'),
            'payment_method': dict(payment.get_payment_method_display()).get(
                payment.payment_method,
                payment.payment_method
            ),
            'transaction_id': payment.transaction_id,
        }
        
        html_message = render_to_string(
            'emails/payment_confirmation.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_shipping_notification(shipment):
        """إرسال إشعار الشحن"""
        subject = f'تم شحن طلبك - رقم التتبع {shipment.tracking_number}'
        customer = shipment.order.customer
        
        context = {
            'customer_name': customer.first_name or customer.username,
            'order_number': shipment.order.order_number,
            'tracking_number': shipment.tracking_number,
            'carrier': shipment.get_carrier_display(),
            'shipped_date': shipment.shipped_date.strftime('%d-%m-%Y'),
            'estimated_delivery': shipment.estimated_delivery.strftime('%d-%m-%Y') if shipment.estimated_delivery else 'قريباً',
        }
        
        html_message = render_to_string(
            'emails/shipping_notification.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_delivery_notification(shipment):
        """إرسال إشعار التسليم"""
        subject = f'تم استلام طلبك - #{shipment.order.order_number}'
        customer = shipment.order.customer
        
        context = {
            'customer_name': customer.first_name or customer.username,
            'order_number': shipment.order.order_number,
            'delivery_date': shipment.delivery_date.strftime('%d-%m-%Y'),
        }
        
        html_message = render_to_string(
            'emails/delivery_notification.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_review_request(order):
        """إرسال طلب تقييم"""
        subject = f'ما رأيك بطلبك؟ - #{order.order_number}'
        customer = order.customer
        
        context = {
            'customer_name': customer.first_name or customer.username,
            'order_number': order.order_number,
            'items': order.items.all(),
            'review_url': f'{settings.SITE_URL}/reviews/add/?order={order.id}',
        }
        
        html_message = render_to_string(
            'emails/review_request.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_order_cancelled_notification(order, reason=''):
        """إرسال إشعار إلغاء الطلب"""
        subject = f'تم إلغاء الطلب - #{order.order_number}'
        customer = order.customer
        
        context = {
            'customer_name': customer.first_name or customer.username,
            'order_number': order.order_number,
            'reason': reason or 'لم يتم تحديد السبب',
            'refund_amount': order.total_price,
        }
        
        html_message = render_to_string(
            'emails/order_cancelled.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_welcome_email(user):
        """إرسال رسالة ترحيب"""
        subject = f'مرحباً بك في نوش إكسبريس!'
        
        context = {
            'user_name': user.first_name or user.username,
            'activation_url': f'{settings.SITE_URL}/accounts/profile/',
        }
        
        html_message = render_to_string(
            'emails/welcome_email.html',
            context
        )
        text_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=True,
        )
    
    @staticmethod
    def send_contact_form_notification(name, email, phone, message, subject):
        """إرسال رسالة تنبيه من نموذج الاتصال"""
        full_subject = f'[الاتصال] {subject}'
        
        email_body = f"""
        اسم المرسل: {name}
        البريد الإلكتروني: {email}
        الهاتف: {phone}
        الموضوع: {subject}
        
        الرسالة:
        {message}
        """
        
        send_mail(
            subject=full_subject,
            message=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['support@noshexpress.com'],
            fail_silently=True,
        )
        
        # ارسل إشعار للعميل
        confirmation_subject = 'شكراً لتواصلك معنا'
        confirmation_message = 'تم استلام رسالتك وسنرد عليك قريباً.'
        
        send_mail(
            subject=confirmation_subject,
            message=confirmation_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )
