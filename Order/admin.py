from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline
from .models import Order, OrderItem, SequentialNumber, OrderStatusHistory
from django.utils.html import format_html

# Inline for OrderItem
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product_name', 'model_name', 'brand', 'color', 'quantity', 'unit_price', 'total_price', 'cost_price', 'total_cost', 'shipping_cost')
    readonly_fields = ('total_price', 'total_cost')
    can_delete = False

# Inline for OrderStatusHistory
class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    fields = ('status', 'changed_at')
    readonly_fields = ('status', 'changed_at')
    can_delete = False
    ordering = ('-changed_at',)

# Admin for Order
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_ref', 'user', 'full_name', 'order_status', 'delivery_type', 'payment_status', 'total_price', 'delivery_charge', 'cod_charge', 'discount_amount', 'final_price', 'created_at')
    list_filter = ('order_status', 'delivery_type', 'payment_status', 'payment_method', 'created_at')
    search_fields = ('order_ref', 'user__username', 'full_name', 'email', 'phone', 'full_address')
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    fieldsets = (
        ('Order Information', {
            'fields': ('order_ref', 'user', 'cart', 'order_status', 'delivery_type', 'created_at', 'updated_at')
        }),
        ('Customer Details', {
            'fields': ('full_name', 'email', 'phone', 'full_address', 'notes')
        }),
        ('Payment Information', {
            'fields': ('payment_method', 'mobile_bank', 'mobile_account_number', 'reference_id', 'bank_name', 'account_holder_name', 'bank_account_number', 'receipt_image', 'payment_status', 'payment_later')
        }),
        ('Financial Details', {
            'fields': ('total_price', 'delivery_charge', 'cod_charge', 'discount_amount', 'final_price', 'amount_paid', 'pay_form_wallet', 'pay_form_mobile_bank', 'pay_form_bank_transfer', 'amount_due', 'total_cost', 'coupon', 'revenue')
        }),
    )
    readonly_fields = ('order_ref', 'user', 'payment_method', 'revenue', 'coupon', 'delivery_charge', 'pay_form_wallet', 'pay_form_mobile_bank', 'pay_form_bank_transfer', 'discount_amount', 'created_at', 'updated_at', 'total_price', 'total_cost', 'final_price', 'amount_due', 'cart')
    list_per_page = 20
    date_hierarchy = 'created_at'

    def save_model(self, request, obj, form, change):
        # Check if order_status has changed
        if change:
            old_order = Order.objects.get(pk=obj.pk)
            if old_order.order_status != obj.order_status:
                # Create a new OrderStatusHistory entry
                OrderStatusHistory.objects.create(
                    order=obj,
                    status=obj.order_status,
                )
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'cart', 'coupon').prefetch_related('items')

# Admin for OrderItem
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product_name', 'model_name', 'brand', 'color', 'quantity', 'unit_price', 'total_price')
    list_filter = ('content_type', 'brand', 'color')
    search_fields = ('order__order_ref', 'product_name', 'model_name', 'brand')
    readonly_fields = ('total_price', 'total_cost')
    list_per_page = 20

# Admin for OrderStatusHistory
@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'changed_at')
    list_filter = ('status', 'changed_at')
    search_fields = ('order__order_ref',)
    readonly_fields = ('order', 'status', 'changed_at')
    ordering = ('-changed_at',)