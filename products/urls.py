from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('category/<str:slug>/', views.category_detail, name='category_detail'),
    path('product/<str:slug>/', views.product_detail, name='product_detail'),
    path('search/', views.search_products, name='search'),
    path('filter/', views.filter_products, name='filter'),
]
