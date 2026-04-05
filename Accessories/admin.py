from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Accessorise, AccessoryColorStock, AFeatures

# Inline for AccessoryColorStock to be displayed within Accessorise admin
class AccessoryColorStockInline(admin.TabularInline):
    model = AccessoryColorStock
    extra = 1
    fields = ('name', 'price', 'profit_margin', 'image_url', 'image_preview', 'stock')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    
    def image_preview(self, obj):
        if obj.image_url:
            return format_html(
                '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px; border: 1px solid #ddd;" />',
                obj.image_url.url
            )
        return "No Image"
    image_preview.short_description = "Preview"

# Inline for AFeatures to be displayed within Accessorise admin
class AFeaturesInline(admin.StackedInline):
    model = AFeatures
    extra = 1
    fields = (
        'brand', 'model', 'made_by', 'weight', 'battery', 'charging_port',
        'Charging', 'charging_time', 'working_time', 'dimensions', 'display',
        'resolution', 'os', 'processor', 'memory', 'connectivity', 'sensors',
        'warranty', 'other_info'
    )
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Accessorise)
class AccessoriseAdmin(admin.ModelAdmin):
    list_display = (
        'device_ref', 'name', 'brand', 'model', 'device_type',
        'available', 'discount', 'main_image_preview', 'created_at'
    )
    list_filter = ('available', 'is_featured', 'device_type', 'brand')
    search_fields = ('name', 'device_ref', 'brand', 'model')
    readonly_fields = ('device_ref', 'main_image_preview', 'created_at', 'updated_at')
    inlines = [AccessoryColorStockInline, AFeaturesInline]
    fieldsets = (
        (None, {
            'fields': ('name', 'brand', 'model', 'device_type', 'device_ref', 'tags')
        }),
        ('Pricing', {
            'fields': ('discount', 'delivery_in_dhaka', 'delivery_out_dhaka')
        }),
        ('Status', {
            'fields': ('available', 'is_featured')
        }),
        ('Description', {
            'fields': ('description',)
        }),
        ('Image Preview', {
            'fields': ('main_image_preview',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    list_per_page = 25
    
    def main_image_preview(self, obj):
        """Display the first available color stock image as main image preview"""
        first_color_stock = obj.color_stocks.first()
        if first_color_stock and first_color_stock.image_url:
            return format_html(
                '<img src="{}" style="width: 100px; height: 100px; object-fit: cover; border-radius: 8px; border: 2px solid #ddd; box-shadow: 0 2px 4px rgba(0,0,0,0.1);" />',
                first_color_stock.image_url.url
            )
        return "No Image Available"
    main_image_preview.short_description = "Main Image"
    
    def get_queryset(self, request):
        """Optimize queryset to reduce database queries"""
        return super().get_queryset(request).prefetch_related('color_stocks')

@admin.register(AccessoryColorStock)
class AccessoryColorStockAdmin(admin.ModelAdmin):
    list_display = ('device_ref', 'accessory', 'name', 'image_preview', 'final_price', 'stock', 'created_at')
    list_filter = ('accessory__device_type', 'accessory__brand')
    search_fields = ('accessory__name', 'name', 'accessory__device_ref')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    list_per_page = 25
    ordering = ('-stock',)
    
    def image_preview(self, obj):
        if obj.image_url:
            return format_html(
                '<img src="{}" style="width: 80px; height: 80px; object-fit: cover; border-radius: 6px; border: 1px solid #ddd; box-shadow: 0 1px 3px rgba(0,0,0,0.1);" />',
                obj.image_url.url
            )
        return "No Image"
    image_preview.short_description = "Image Preview"

    def final_price(self, obj):
        if obj.price is None:
            return 0

        # Step 1: add profit
        if obj.profit_margin:
            base_price = obj.price + obj.profit_margin
        else:
            base_price = obj.price

        # Step 2: subtract discount from Accessorise
        discount = obj.accessory.discount or 0
        final_price = max(base_price - discount, 0)

        return round(final_price, 2)
    
    def device_ref(self, obj):
        return obj.accessory.device_ref

    final_price.short_description = "Final Price"
    device_ref.short_description = "Device Ref"
    
    fieldsets = (
        (None, {
            'fields': ('accessory', 'name', 'stock')
        }),
        ('Image', {
            'fields': ('image_url', 'image_preview')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(AFeatures)
class AFeaturesAdmin(admin.ModelAdmin):
    list_display = ('accessorise', 'brand', 'model', 'created_at')
    search_fields = ('accessorise__name', 'brand', 'model')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('accessorise', 'brand', 'model', 'made_by')
        }),
        ('Physical Specifications', {
            'fields': ('weight', 'dimensions'),
            'classes': ('collapse',)
        }),
        ('Power & Charging', {
            'fields': ('battery', 'charging_port', 'Charging', 'charging_time', 'working_time'),
            'classes': ('collapse',)
        }),
        ('Display & Performance', {
            'fields': ('display', 'resolution', 'os', 'processor', 'memory'),
            'classes': ('collapse',)
        }),
        ('Connectivity & Sensors', {
            'fields': ('connectivity', 'sensors'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('warranty', 'other_info'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )