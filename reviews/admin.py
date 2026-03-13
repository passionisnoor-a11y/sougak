from django.contrib import admin
from .models import ProductReview, SellerReview, ReviewReply

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'is_verified_purchase', 'created_at']
    list_filter = ['rating', 'is_verified_purchase', 'created_at']
    search_fields = ['product__name', 'user__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(SellerReview)
class SellerReviewAdmin(admin.ModelAdmin):
    list_display = ['seller', 'customer', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['seller__username', 'customer__username']
    readonly_fields = ['created_at']

@admin.register(ReviewReply)
class ReviewReplyAdmin(admin.ModelAdmin):
    list_display = ['review', 'user', 'created_at']
    search_fields = ['review__product__name', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
