from django.contrib import admin
from .models import Accessorise, AccessoryColorStock, AFeatures

# Inline for AccessoryColorStock to be displayed within Accessorise admin
class AccessoryColorStockInline(admin.TabularInline):
    model = AccessoryColorStock
    extra = 1
    fields = ('name', 'image_url', 'stock')
    readonly_fields = ('created_at', 'updated_at')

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
        'final_price_bdt', 'available', 'is_featured', 'created_at'
    )
    list_filter = ('available', 'is_featured', 'device_type', 'brand')
    search_fields = ('name', 'device_ref', 'brand', 'model')
    readonly_fields = ('device_ref', 'created_at', 'updated_at')
    inlines = [AccessoryColorStockInline, AFeaturesInline]
    fieldsets = (
        (None, {
            'fields': ('name', 'brand', 'model', 'device_type', 'device_ref')
        }),
        ('Pricing', {
            'fields': ('price', 'profit_margin', 'discount', 'delivery_in_dhaka', 'delivery_out_dhaka')
        }),
        ('Status', {
            'fields': ('available', 'is_featured')
        }),
        ('Description', {
            'fields': ('description',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    list_per_page = 25

@admin.register(AccessoryColorStock)
class AccessoryColorStockAdmin(admin.ModelAdmin):
    list_display = ('accessory', 'name', 'stock', 'created_at')
    list_filter = ('accessory__device_type',)
    search_fields = ('accessory__name', 'name')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25

@admin.register(AFeatures)
class AFeaturesAdmin(admin.ModelAdmin):
    list_display = ('accessorise', 'brand', 'model', 'created_at')
    search_fields = ('accessorise__name', 'brand', 'model')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25