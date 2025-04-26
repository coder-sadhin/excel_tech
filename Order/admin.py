from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        'product_name', 'model_name', 'brand', 'color',
        'quantity', 'unit_price', 'original_price',
        'shipping_cost', 'cost_price', 'total_cost', 'total_price'
    )

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('status', 'changed_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'order_ref', 'delivery_type', 'payment_method', 'order_status', 'payment_status', 'final_price', 'amount_paid', 'amount_due', 'created_at')
    list_filter = ('order_status', 'payment_status', 'delivery_type', 'payment_method', 'created_at')
    search_fields = ('order_ref', 'user__username', 'user__email', 'phone', 'email')

    readonly_fields = (
        'created_at', 'updated_at', 'order_ref',
        'amount_paid', 'amount_due',
        'total_price', 'total_cost',
        'discount_amount', 'final_price',
        'cart',
    )

    inlines = [OrderItemInline, OrderStatusHistoryInline]

    fieldsets = (
        ("Order Info", {
            'fields': ('user', 'cart', 'cat_char', 'order_ref', 'tracking_number', 'order_status')
        }),
        ("Payment Info", {
            'fields': ('delivery_type', 'payment_method', 'mobile_bank', 'mobile_account_number', 'reference_id', 'bank_name', 'account_holder_name', 'bank_account_number', 'receipt_image', 'payment_status', 'payment_later')
        }),
        ("Address Info", {
            'fields': ('full_name', 'email', 'phone', 'full_address', 'city', 'postal_code', 'notes')
        }),
        ("Price Summary", {
            'fields': ('total_price', 'total_cost', 'discount_amount', 'final_price', 'amount_paid', 'amount_due', 'coupon')
        }),
        ("Timestamps", {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product_name', 'model_name', 'brand', 'quantity', 'unit_price', 'total_price')
    list_filter = ('brand',)
    search_fields = ('product_name', 'model_name', 'brand')

    readonly_fields = (
        'order', 'product', 'product_name', 'variant', 'model_name', 'brand',
        'quantity', 'color', 'unit_price', 'original_price',
        'shipping_cost', 'cost_price', 'total_cost', 'total_price',
        'created_at', 'updated_at'
    )

@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'changed_at')
    list_filter = ('status', 'changed_at')
    readonly_fields = ('order', 'status', 'changed_at')
