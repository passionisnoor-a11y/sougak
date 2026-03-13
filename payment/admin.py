from django.contrib import admin
from .models import Payment, PaymentLog, Transaction


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'amount', 'status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('order__order_number', 'transaction_id', 'user__username')
    readonly_fields = ('stripe_payment_intent', 'stripe_charge_id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('معلومات الطلب', {
            'fields': ('order', 'user', 'amount', 'currency', 'status')
        }),
        ('طريقة الدفع', {
            'fields': ('payment_method', 'transaction_id')
        }),
        ('بيانات Stripe', {
            'fields': ('stripe_payment_intent', 'stripe_charge_id'),
            'classes': ('collapse',)
        }),
        ('التواريخ', {
            'fields': ('created_at', 'updated_at', 'paid_at')
        }),
        ('ملاحظات', {
            'fields': ('notes',)
        }),
    )
    
    def has_add_permission(self, request):
        return False


@admin.register(PaymentLog)
class PaymentLogAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'event_type', 'created_at')
    list_filter = ('event_type', 'created_at')
    search_fields = ('payment__transaction_id', 'message')
    readonly_fields = ('payment', 'event_type', 'message', 'response_data', 'created_at')
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'transaction_type', 'amount', 'status', 'created_at')
    list_filter = ('transaction_type', 'status', 'created_at')
    search_fields = ('payment__transaction_id', 'reference_id')
    readonly_fields = ('payment', 'created_at')
    
    fieldsets = (
        ('معلومات العملية', {
            'fields': ('payment', 'transaction_type', 'amount', 'status')
        }),
        ('المعرفات', {
            'fields': ('reference_id', 'created_at')
        }),
    )
