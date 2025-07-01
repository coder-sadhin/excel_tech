from django.contrib import admin
from django.db.models import Sum
from .models import Accessorise, AccessoriseImage, AFeatures, AccessoryColorStock

class AccessoryColorStockInline(admin.TabularInline):
    model = AccessoryColorStock
    extra = 1
    fields = ['color', 'stock']
    readonly_fields = ['created_at', 'updated_at']

class AccessoriseImageInline(admin.TabularInline):
    model = AccessoriseImage
    extra = 1
    fields = ['image_url']
    readonly_fields = ['created_at', 'updated_at']

class AFeaturesInline(admin.StackedInline):
    model = AFeatures
    extra = 0
    fields = [
        'brand', 'speaker', 'model', 'made_by', 'weight', 'battery', 'charging_port',
        'Charging', 'charging_time', 'working_time', 'dimensions', 'display', 'resolution',
        'os', 'processor', 'memory', 'connectivity', 'sensors', 'warranty', 'other_info'
    ]
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Accessorise)
class AccessoriseAdmin(admin.ModelAdmin):
    list_display = ['device_ref', 'name', 'model', 'device_type', 'price', 'total_stock', 'is_featured', 'available', 'created_at']
    list_filter = ['device_type', 'is_featured', 'available', 'created_at']
    search_fields = ['name', 'device_ref', 'description']
    inlines = [AccessoryColorStockInline, AccessoriseImageInline, AFeaturesInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'model', 'brand', 'device_type', 'is_featured', 'available')
        }),
        ('Pricing', {
            'fields': ('price', 'profit_margin', 'delivery_in_dhaka', 'delivery_out_dhaka', 'discount')
        }),
        ('Description', {
            'fields': ('description',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['device_ref', 'created_at', 'updated_at']
    list_editable = ['is_featured', 'available']
    list_per_page = 20

    def total_stock(self, obj):
        return obj.color_stocks.aggregate(total_stock=Sum('stock'))['total_stock'] or 0
    total_stock.short_description = 'Total Stock'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('device_type').prefetch_related('colors', 'color_stocks')

@admin.register(AccessoryColorStock)
class AccessoryColorStockAdmin(admin.ModelAdmin):
    list_display = ['accessory', 'color', 'stock', 'created_at']
    list_filter = ['color', 'created_at']
    search_fields = ['accessory__name', 'accessory__device_ref', 'color__name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('accessory', 'color')

@admin.register(AccessoriseImage)
class AccessoriseImageAdmin(admin.ModelAdmin):
    list_display = ['accessorise', 'image_url', 'created_at']
    list_filter = ['created_at']
    search_fields = ['accessorise__name', 'accessorise__device_ref']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('accessorise')

@admin.register(AFeatures)
class AFeaturesAdmin(admin.ModelAdmin):
    list_display = ['accessorise', 'brand', 'model', 'created_at']
    list_filter = ['created_at']
    search_fields = ['accessorise__name', 'accessorise__device_ref', 'brand', 'model']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('accessorise', 'brand', 'model', 'made_by', 'weight')
        }),
        ('Technical Specifications', {
            'fields': ('speaker', 'battery', 'charging_port', 'Charging', 'charging_time', 'working_time')
        }),
        ('Physical Specifications', {
            'fields': ('dimensions', 'display', 'resolution')
        }),
        ('Software and Connectivity', {
            'fields': ('os', 'processor', 'memory', 'connectivity', 'sensors')
        }),
        ('Additional Information', {
            'fields': ('warranty', 'other_info')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    list_per_page = 20

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('accessorise')