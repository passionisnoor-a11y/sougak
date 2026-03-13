from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile, Address

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        if password != password_confirm:
            messages.error(request, 'كلمات المرور غير متطابقة!')
            return redirect('accounts:register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'اسم المستخدم موجود بالفعل!')
            return redirect('accounts:register')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.create(user=user)
        messages.success(request, 'تم التسجيل بنجاح!')
        return redirect('accounts:login')
    
    return render(request, 'accounts/register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'تم تسجيل الدخول بنجاح!')
            return redirect('products:product_list')
        else:
            messages.error(request, 'بيانات دخول غير صحيحة!')
    
    return render(request, 'accounts/login.html')

def user_logout(request):
    logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح!')
    return redirect('products:product_list')

@login_required(login_url='accounts:login')
def profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    addresses = request.user.addresses.all()
    context = {
        'profile': profile,
        'addresses': addresses,
    }
    return render(request, 'accounts/profile.html', context)

@login_required(login_url='accounts:login')
def edit_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        profile.phone = request.POST.get('phone', '')
        profile.address = request.POST.get('address', '')
        profile.city = request.POST.get('city', '')
        profile.country = request.POST.get('country', '')
        profile.postal_code = request.POST.get('postal_code', '')
        profile.bio = request.POST.get('bio', '')
        profile.save()
        
        messages.success(request, 'تم تحديث الملف الشخصي بنجاح!')
        return redirect('accounts:profile')
    
    context = {'profile': profile}
    return render(request, 'accounts/edit_profile.html', context)

@login_required(login_url='accounts:login')
def addresses_list(request):
    addresses = request.user.addresses.all()
    context = {'addresses': addresses}
    return render(request, 'accounts/addresses_list.html', context)

@login_required(login_url='accounts:login')
def add_address(request):
    if request.method == 'POST':
        address = Address.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            phone_number=request.POST.get('phone_number'),
            address_line1=request.POST.get('address_line1'),
            address_line2=request.POST.get('address_line2', ''),
            city=request.POST.get('city'),
            state=request.POST.get('state', ''),
            country=request.POST.get('country'),
            postal_code=request.POST.get('postal_code'),
            is_default=request.POST.get('is_default', False) == 'on'
        )
        messages.success(request, 'تم إضافة العنوان بنجاح!')
        return redirect('accounts:addresses_list')
    
    return render(request, 'accounts/add_address.html')

@login_required(login_url='accounts:login')
def edit_address(request, id):
    address = get_object_or_404(Address, id=id, user=request.user)
    if request.method == 'POST':
        address.full_name = request.POST.get('full_name')
        address.phone_number = request.POST.get('phone_number')
        address.address_line1 = request.POST.get('address_line1')
        address.address_line2 = request.POST.get('address_line2', '')
        address.city = request.POST.get('city')
        address.state = request.POST.get('state', '')
        address.country = request.POST.get('country')
        address.postal_code = request.POST.get('postal_code')
        address.is_default = request.POST.get('is_default', False) == 'on'
        address.save()
        messages.success(request, 'تم تحديث العنوان بنجاح!')
        return redirect('accounts:addresses_list')
    
    context = {'address': address}
    return render(request, 'accounts/edit_address.html', context)

@login_required(login_url='accounts:login')
def delete_address(request, id):
    address = get_object_or_404(Address, id=id, user=request.user)
    address.delete()
    messages.success(request, 'تم حذف العنوان بنجاح!')
    return redirect('accounts:addresses_list')
