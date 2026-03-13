from django.db import models
from django.contrib.auth.models import User
from products.models import Product
from django.core.validators import MinValueValidator, MaxValueValidator

class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='product_reviews')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=200)
    comment = models.TextField()
    is_verified_purchase = models.BooleanField(default=False)
    helpful_count = models.IntegerField(default=0)
    unhelpful_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'تقييم المنتج'
        verbose_name_plural = 'تقييمات المنتجات'
        unique_together = ('product', 'user')
        ordering = ['-created_at']
    
    def __str__(self):
        return f'تقييم {self.product.name} من {self.user.username}'


class SellerReview(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_reviews')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_reviews_given')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'تقييم البائع'
        verbose_name_plural = 'تقييمات البائعين'
        unique_together = ('seller', 'customer')
    
    def __str__(self):
        return f'تقييم البائع {self.seller.username} من {self.customer.username}'


class ReviewReply(models.Model):
    review = models.ForeignKey(ProductReview, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'رد على التقييم'
        verbose_name_plural = 'الردود على التقييمات'
    
    def __str__(self):
        return f'رد من {self.user.username} على تقييم {self.review.product.name}'
