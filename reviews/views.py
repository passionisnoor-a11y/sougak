from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ProductReview, SellerReview, ReviewReply
from products.models import Product
from django.contrib.auth.models import User

@login_required(login_url='accounts:login')
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # التحقق من أن المستخدم قد اشترى المنتج من قبل
    from orders.models import OrderItem
    purchased = OrderItem.objects.filter(
        product=product,
        order__customer=request.user
    ).exists()
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        title = request.POST.get('title', '')
        comment = request.POST.get('comment', '')
        
        # تحديث أو إنشاء المراجعة
        review, created = ProductReview.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={
                'rating': rating,
                'title': title,
                'comment': comment,
                'is_verified_purchase': purchased,
            }
        )
        
        # تحديث تقييم المنتج
        reviews = product.reviews.all()
        avg_rating = sum([r.rating for r in reviews]) / len(reviews)
        product.rating = round(avg_rating, 1)
        product.num_reviews = reviews.count()
        product.save()
        
        messages.success(request, 'تمت إضافة تقييمك بنجاح!')
        return redirect('products:product_detail', slug=product.slug)
    
    # التحقق من وجود مراجعة قديمة
    existing_review = ProductReview.objects.filter(
        product=product,
        user=request.user
    ).first()
    
    context = {
        'product': product,
        'purchased': purchased,
        'existing_review': existing_review,
    }
    return render(request, 'reviews/add_review.html', context)

@login_required(login_url='accounts:login')
def edit_review(request, review_id):
    review = get_object_or_404(ProductReview, id=review_id, user=request.user)
    
    if request.method == 'POST':
        review.rating = int(request.POST.get('rating', review.rating))
        review.title = request.POST.get('title', review.title)
        review.comment = request.POST.get('comment', review.comment)
        review.save()
        
        # تحديث تقييم المنتج
        product = review.product
        reviews = product.reviews.all()
        avg_rating = sum([r.rating for r in reviews]) / len(reviews)
        product.rating = round(avg_rating, 1)
        product.save()
        
        messages.success(request, 'تم تحديث التقييم بنجاح!')
        return redirect('products:product_detail', slug=product.slug)
    
    context = {'review': review}
    return render(request, 'reviews/edit_review.html', context)

@login_required(login_url='accounts:login')
def delete_review(request, review_id):
    review = get_object_or_404(ProductReview, id=review_id, user=request.user)
    product = review.product
    review.delete()
    
    # تحديث تقييم المنتج
    reviews = product.reviews.all()
    if reviews.exists():
        avg_rating = sum([r.rating for r in reviews]) / len(reviews)
        product.rating = round(avg_rating, 1)
        product.num_reviews = reviews.count()
    else:
        product.rating = 0
        product.num_reviews = 0
    product.save()
    
    messages.success(request, 'تم حذف التقييم بنجاح!')
    return redirect('products:product_detail', slug=product.slug)

@login_required(login_url='accounts:login')
def add_seller_review(request, seller_id):
    seller = get_object_or_404(User, id=seller_id)
    
    # التحقق من أن المستخدم قد اشترى من هذا البائع
    from orders.models import Order
    purchased = Order.objects.filter(
        customer=request.user,
        items__product__seller=seller
    ).exists()
    
    if not purchased:
        messages.error(request, 'لا يمكنك تقييم بائع لم تشتري منه!')
        return redirect('products:product_list')
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        
        # تحديث أو إنشاء المراجعة
        review, created = SellerReview.objects.update_or_create(
            seller=seller,
            customer=request.user,
            defaults={
                'rating': rating,
                'comment': comment,
            }
        )
        
        messages.success(request, 'تم تقييم البائع بنجاح!')
        return redirect('products:product_list')
    
    context = {'seller': seller}
    return render(request, 'reviews/add_seller_review.html', context)
