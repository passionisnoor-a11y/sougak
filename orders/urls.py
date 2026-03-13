from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.orders_list, name='list'),
    path('<int:order_id>/', views.order_detail, name='detail'),
    path('create/', views.create_order, name='create_order'),
    path('<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
]
