import requests
from django.contrib import admin, messages
from django.urls import reverse
from django.contrib.contenttypes.admin import GenericTabularInline
from .models import Order, OrderItem, SequentialNumber, OrderStatusHistory
from django.utils.html import format_html
from django.conf import settings
from django import forms
from simple_history.admin import SimpleHistoryAdmin
from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _

# Inline for OrderItem
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product_image', 'product_name', 'model_name', 'brand','ram_rom', 'color', 'quantity', 'unit_price', 'total_price', 'cost_price', 'total_cost', 'shipping_cost')
    readonly_fields = (
        'product_image', 'product_name', 'model_name', 'brand', 'ram_rom', 
        'color', 'quantity', 'unit_price', 'total_price', 'cost_price', 
        'total_cost', 'shipping_cost'
    )
    can_delete = False  # Disable deletion of OrderItem

    def has_delete_permission(self, request, obj=None):
        """Disable delete permission for OrderItem."""
        return False

    def ram_rom(self, obj):
        """Display RAM/ROM if available, else N/A"""
        if hasattr(obj, 'variant') and obj.variant:
            ram = getattr(obj.variant, 'ram', None)
            rom = getattr(obj.variant, 'storage', None)
            if ram and rom:
                return f"{ram}/{rom}"
        return "N/A"

    ram_rom.short_description = "RAM/ROM"

    def product_image(self, obj):
        """Display product image preview based on the product type and color"""
        if not obj.product:
            return format_html(
                '<div style="width: 60px; height: 60px; background-color: #f3f4f6; border-radius: 4px; display: flex; align-items: center; justify-content: center;">'
                '<span style="color: #9ca3af; font-size: 12px;">No Image</span>'
                '</div>'
            )

        # Check if it's a Device
        if hasattr(obj.product, 'variants') and obj.variant:
            # Device image logic
            color_stocks = obj.variant.color_stocks.all()
            
            # Try to find matching color first
            if obj.color:
                for stock in color_stocks:
                    if stock.name and stock.name.lower() == obj.color.lower() and stock.image_url:
                        return format_html(
                            '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px; border: 1px solid #e5e7eb;" />',
                            stock.image_url.url
                        )
            
            # Fallback to first available image
            first_stock = color_stocks.first()
            if first_stock and first_stock.image_url:
                return format_html(
                    '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px; border: 1px solid #e5e7eb;" />',
                    first_stock.image_url.url
                )

        # Check if it's an Accessory
        elif hasattr(obj.product, 'color_stocks'):
            # Accessory image logic
            color_stocks = obj.product.color_stocks.all()
            
            # Try to find matching color first
            if obj.color:
                for stock in color_stocks:
                    if stock.name and stock.name.lower() == obj.color.lower() and stock.image_url:
                        return format_html(
                            '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px; border: 1px solid #e5e7eb;" />',
                            stock.image_url.url
                        )
            
            # Fallback to first available image
            first_stock = color_stocks.first()
            if first_stock and first_stock.image_url:
                return format_html(
                    '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px; border: 1px solid #e5e7eb;" />',
                    first_stock.image_url.url
                )

        # No image available
        return format_html(
            '<div style="width: 60px; height: 60px; background-color: #f3f4f6; border-radius: 4px; display: flex; align-items: center; justify-content: center; border: 1px solid #e5e7eb;">'
            '<svg width="24" height="24" fill="none" stroke="#9ca3af" viewBox="0 0 24 24">'
            '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path>'
            '</svg>'
            '</div>'
        )

    product_image.short_description = "Image"

    

# Inline for OrderStatusHistory
class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    fields = ('status', 'changed_at')
    readonly_fields = ('status', 'changed_at')
    can_delete = False
    ordering = ('-changed_at',)

# Define allowed editable statuses
ALLOWED_EDIT_STATUSES = [
    "pending",
    "confirmed",
    "processing",
    "waiting_for_shipment",
    "shipped",
    "out_for_delivery",
    "cancelled",
]

NON_PREORDER_STATUSES = [
    "pending",
    "confirmed",
    "processing",
    "cancelled",
]

class OrderAdminForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            if self.instance.delivery_type == 'preorder':
                allowed = ALLOWED_EDIT_STATUSES
            else:
                allowed = NON_PREORDER_STATUSES

            # Filter choices to only allowed statuses
            allowed_choices = [choice for choice in self.fields['order_status'].choices if choice[0] in allowed]
            self.fields['order_status'].choices = allowed_choices

# Admin for Order
@admin.register(Order)
class OrderAdmin(SimpleHistoryAdmin):
    form = OrderAdminForm

    list_display = ('order_ref', 'full_name', 'order_status', 'delivery_type', 'payment_status', 'total_price', 'final_price', 'created_at', 'process_delivery_button')
    list_filter = ('order_status', 'delivery_type', 'payment_status', 'payment_method', 'created_at')
    search_fields = ('order_ref', 'user__username', 'full_name', 'email', 'phone', 'full_address')
    inlines = [OrderItemInline, OrderStatusHistoryInline]

    fieldsets = (
        ('Order Information', {
            'fields': ('order_ref', 'consignment_id', 'tracking_code', 'user', 'cart', 'order_status', 'delivery_type', 'created_at', 'updated_at')
        }),
        ('Customer Details', {
            'fields': ('full_name', 'email', 'phone', 'full_address', 'notes')
        }),
        ('Payment Information', {
            'fields': ('payment_method', 'mobile_bank', 'mobile_account_number', 'reference_id', 'bank_name', 'account_holder_name', 'bank_account_number', 'receipt_image_preview', 'payment_status', 'payment_later')
        }),
        ('Financial Details', {
            'fields': ('total_price', 'delivery_charge', 'cod_charge', 'discount_amount', 'final_price', 'amount_paid', 'pay_form_wallet', 'pay_form_mobile_bank', 'pay_form_bank_transfer', 'amount_due', 'total_cost', 'coupon', 'revenue')
        }),
    )
    readonly_fields = ('order_ref', 'consignment_id', 'tracking_code', 'user', 'payment_method', 'revenue', 'coupon', 'delivery_charge', 'pay_form_wallet', 'pay_form_mobile_bank', 'pay_form_bank_transfer', 'discount_amount', 'created_at', 'updated_at', 'total_price', 'total_cost', 'final_price', 'amount_due', 'cart', 'receipt_image_preview',)
    list_per_page = 20
    date_hierarchy = 'created_at'

    def process_delivery_button(self, obj):
        # Disable button if payment is pending or rejected
        if str(obj.payment_status).lower() == 'pending':
            return format_html(
                '<span title="Payment not verified yet" '
                'style="color: white; background-color: orange; padding: 5px 10px; border-radius: 5px;">'
                'N/A </span>'
            )
        if str(obj.payment_status).lower() == 'rejected':
            return format_html(
                '<span title="Payment Rejected" '
                'style="color: white; background-color: red; padding: 5px 10px; border-radius: 5px;">'
                'N/A </span>'
            )

        # Delivered status badge - not editable
        if obj.order_status.lower() == 'delivered':
            return format_html(
                '<span style="color: white; background-color: green; padding: 5px 10px; border-radius: 5px;">Delivered</span>'
            )
        # Cancelled status badge
        elif obj.order_status.lower() == 'cancelled':
            return format_html(
                '<span style="color: white; background-color: red; padding: 5px 10px; border-radius: 5px;">Cancelled</span>'
            )

        # Special case for preorder + out_for_delivery: show button to process delivery
        if obj.delivery_type == 'preorder' and obj.consignment_id == 'N/A':
            if obj.order_status.lower() == 'out_for_delivery':
                # If preorder is out for delivery, show button to process delivery
                url = reverse('admin:process_to_delivery', args=[obj.pk])
                return format_html(
                    '<a class="button" title="Process Preorder Delivery" '
                    'style="background-color: blue; color: white; padding: 5px 10px; border-radius: 5px;" '
                    'href="{}">POD</a>',
                    url
                )
            else:
                return format_html(
                    '<span title="waiting for shipment" style="color: white; background-color: gray; padding: 5px 10px; border-radius: 5px;">Preorder</span>'
                )

        # Processing (has consignment_id)
        if obj.consignment_id and obj.consignment_id != 'N/A':
            return format_html(
                '<span style="color: white; background-color: gray; padding: 5px 10px; border-radius: 5px;">Processing</span>'
            )

        # Default: show button to process delivery if not yet processed
        url = reverse('admin:process_to_delivery', args=[obj.pk])
        return format_html(
            '<a class="button" title="Sending Delivery Request" '
            'style="background-color: blue; color: white; padding: 5px 10px; border-radius: 5px;" '
            'href="{}">SDR</a>',
            url
        )
    
    def receipt_image_preview(self, obj):
        if obj.receipt_image:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" style="max-height:150px; max-width:300px; border:1px solid #ccc;"/>'
                '</a>',
                obj.receipt_image.url,  # link to full image
                obj.receipt_image.url   # thumbnail in admin
            )
        return "No receipt uploaded"

    receipt_image_preview.short_description = "Receipt Image"

    process_delivery_button.short_description = "Delivery Action"
    process_delivery_button.allow_tags = True

    def get_urls(self):
        """
        Add a custom admin URL for processing a single order.
        """
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('process-to-delivery/<int:order_id>/', self.admin_site.admin_view(self.process_single_order), name='process_to_delivery'),
        ]
        return custom_urls + urls

    def process_single_order(self, request, order_id):
        """
        Handles clicking the Process button for a single order.
        """
        order = self.get_queryset(request).get(pk=order_id)

        if order.consignment_id != 'N/A' and order.consignment_id:
            self.message_user(request, "This order is already processed to delivery.", level=messages.WARNING)
            return self.response_post_save_change(request, order)

        api_base = settings.STEADFAST_API['api_url']
        api_key = settings.STEADFAST_API['api_key']
        secret_key = settings.STEADFAST_API['secret_key']
        endpoint = f"{api_base}create_order"

        payload = {
            "invoice": str(order.order_ref),
            "recipient_name": order.full_name[:100],
            "recipient_phone": str(order.phone),
            "recipient_email": order.email or "",
            "recipient_address": order.full_address[:250],
            "cod_amount": float(order.amount_due),
            "note": order.notes or "",
            "item_description": ", ".join([f"{item.product.name} x{item.quantity}" for item in order.items.all()]),
            "total_lot": order.items.count(),
        }

        headers = {
            "Api-Key": api_key,
            "Secret-Key": secret_key,
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(endpoint, json=payload, headers=headers)
            if response.status_code == 200:
                res_data = response.json()
                if res_data.get("status") == 200:
                    consignment = res_data.get("consignment", {})
                    order.consignment_id = consignment.get("consignment_id")
                    order.tracking_code = consignment.get("tracking_code")
                    order.order_status = consignment.get("status")
                    order.save()
                    self.message_user(request, "Order successfully sent to Steadfast.", level=messages.SUCCESS)
                else:
                    self.message_user(request, f"Failed: {res_data.get('message', 'Unknown error')}", level=messages.ERROR)
            else:
                self.message_user(request, "Failed to contact Steadfast API.", level=messages.ERROR)
        except Exception as e:
            self.message_user(request, f"Error: {str(e)}", level=messages.ERROR)

        return self.response_post_save_change(request, order)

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

    def has_delete_permission(self, request, obj=None):
        return False

    def delete_model(self, request, obj):
        pass

    def delete_queryset(self, request, queryset):
        pass


class CustomAdminSite(AdminSite):
    def index(self, request, extra_context=None):
        if extra_context is None:
            extra_context = {}

        # Show only the latest 5–10 new/pending orders
        extra_context['new_orders'] = Order.objects.filter(
            status='pending'
        ).order_by('-created_at')[:8]
        return super().index(request, extra_context=extra_context)

# Use the custom site
custom_admin_site = CustomAdminSite(name='admin')

# Admin for OrderItem
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product_image', 'product_name', 'model_name', 'brand', 'color', 'quantity', 'unit_price', 'total_price')
    list_filter = ('content_type', 'brand', 'color')
    search_fields = ('order__order_ref', 'product_name', 'model_name', 'brand')
    readonly_fields = ('product_image', 'total_price', 'total_cost')
    list_per_page = 20

    def product_image(self, obj):
        """Display product image preview for OrderItem list view"""
        if not obj.product:
            return "No Image"

        # Check if it's a Device
        if hasattr(obj.product, 'variants') and obj.variant:
            color_stocks = obj.variant.color_stocks.all()
            
            # Try to find matching color first
            if obj.color:
                for stock in color_stocks:
                    if stock.name and stock.name.lower() == obj.color.lower() and stock.image_url:
                        return format_html(
                            '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                            stock.image_url.url
                        )
            
            # Fallback to first available image
            first_stock = color_stocks.first()
            if first_stock and first_stock.image_url:
                return format_html(
                    '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                    first_stock.image_url.url
                )

        # Check if it's an Accessory
        elif hasattr(obj.product, 'color_stocks'):
            color_stocks = obj.product.color_stocks.all()
            
            # Try to find matching color first
            if obj.color:
                for stock in color_stocks:
                    if stock.name and stock.name.lower() == obj.color.lower() and stock.image_url:
                        return format_html(
                            '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                            stock.image_url.url
                        )
            
            # Fallback to first available image
            first_stock = color_stocks.first()
            if first_stock and first_stock.image_url:
                return format_html(
                    '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                    first_stock.image_url.url
                )

        return "No Image"

    product_image.short_description = "Image"

# Admin for OrderStatusHistory
@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'changed_at')
    list_filter = ('status', 'changed_at')
    search_fields = ('order__order_ref',)
    ordering = ('-changed_at',)
    


