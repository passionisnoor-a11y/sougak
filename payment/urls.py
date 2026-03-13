from django.urls import path
from . import views

app_name = 'payment'

urlpatterns = [
    path('order/<int:order_id>/', views.payment_page, name='payment_page'),
    path('create-intent/', views.create_payment_intent, name='create_intent'),
    path('process/', views.process_payment, name='process_payment'),
    path('stripe-webhook/', views.stripe_webhook, name='stripe_webhook'),
    path('success/<int:order_id>/', views.payment_success, name='success'),
    path('failed/<int:order_id>/', views.payment_failed, name='failed'),
]
