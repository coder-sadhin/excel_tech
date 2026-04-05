from django.contrib import admin
from django.db.models import Sum
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.contrib.admin.views.main import ChangeList
from django import forms
from django.db.models.functions import Coalesce
from .models import (
    ColorStock,
    Device,
    DeviceVariant,
    BodyInfo,
    Display,
    Platform,
    Memory,
    MainCamera,
    SelfieCamera,
    Sound,
    Connectivity,
    Features,
    Battery,
)

# Inline Admin Classes for Related Models
class ColorStockInline(admin.TabularInline):
    model = ColorStock
    extra = 1
    min_num = 0
    can_delete = True
    fields = ('name', 'stock', 'image_url', 'image_preview')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        """Display a small preview of the color stock image."""
        if obj.image_url:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                obj.image_url.url
            )
        return "No Image"
    image_preview.short_description = "Image Preview"

class DeviceVariantInline(admin.StackedInline):
    model = DeviceVariant
    extra = 1
    inlines = [ColorStockInline]  # Add ColorStockInline here to manage color stock within variants

class BodyInfoInline(admin.StackedInline):
    model = BodyInfo
    extra = 1

class DisplayInline(admin.StackedInline):
    model = Display
    extra = 1

class PlatformInline(admin.StackedInline):
    model = Platform
    extra = 1

class MemoryInline(admin.StackedInline):
    model = Memory
    extra = 1

class MainCameraInline(admin.StackedInline):
    model = MainCamera
    extra = 1

class SelfieCameraInline(admin.StackedInline):
    model = SelfieCamera
    extra = 1

class SoundInline(admin.StackedInline):
    model = Sound
    extra = 1

class ConnectivityInline(admin.StackedInline):
    model = Connectivity
    extra = 1

class FeaturesInline(admin.StackedInline):
    model = Features
    extra = 1

class BatteryInline(admin.StackedInline):
    model = Battery
    extra = 1

class DeviceTypeFilter(admin.SimpleListFilter):
    title = 'Device Type' 
    parameter_name = 'device_type'

    def lookups(self, request, model_admin):
        return (
            ('20', 'Used Phone'),
            ('13', 'Official Phone'),
            ('1', 'Unofficial Phone'),
        )

    def queryset(self, request, queryset):
        """
        Filter the results based on the choice selected.
        """
        if self.value():
            return queryset.filter(device__device_type=self.value())
        return queryset
    
class DeviceTypeFilter_Admin(admin.SimpleListFilter):
    title = 'Device Type'
    parameter_name = 'device_type'

    def lookups(self, request, model_admin):
        return (
            ('20', 'Used Phone'),
            ('13', 'Official Phone'),
            ('1', 'Unofficial Phone'),
        )

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(device_type_id=int(self.value()))
        return queryset


class DeviceVariantChangeList(ChangeList):
    """Custom ChangeList with annotation + safe default ordering"""

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        # Annotate total stock
        qs = qs.annotate(
            _total_stock=Coalesce(Sum('color_stocks__stock'), 0)
        )

        # ✅ Use request.GET instead of get_ordering (safer)
        if 'o' not in request.GET:
            qs = qs.order_by('-_total_stock')

        return qs


@admin.register(DeviceVariant)
class DeviceVariantAdmin(admin.ModelAdmin):
    list_display = (
        'get_device_ref',
        'device',
        'ram',
        'storage',
        'price',
        'total_stock',
        'main_image_preview'
    )

    list_filter = (
        'device__device_ref',
        DeviceTypeFilter
    )

    search_fields = (
        'device__device_ref',
        'device__model_name',
        'ram',
        'storage'
    )

    inlines = [ColorStockInline]

    def get_changelist(self, request, **kwargs):
        return DeviceVariantChangeList

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        # Must annotate here too
        return qs.annotate(
            _total_stock=Coalesce(Sum('color_stocks__stock'), 0)
        )

    # -----------------------------
    # Custom Columns
    # -----------------------------

    def get_device_ref(self, obj):
        return obj.device.device_ref if obj.device else ''
    get_device_ref.short_description = 'Device Ref'
    get_device_ref.admin_order_field = 'device__device_ref'

    @admin.display(
        description='Total Stock',
        ordering='_total_stock'
    )
    def total_stock(self, obj):
        return getattr(obj, '_total_stock', 0)

    def main_image_preview(self, obj):
        first_color_stock = obj.color_stocks.first()

        if first_color_stock and first_color_stock.image_url:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; object-fit: cover; border-radius: 4px;" />',
                first_color_stock.image_url.url
            )

        return "No Image"

    main_image_preview.short_description = "Main Image"

class DeviceAdminForm(forms.ModelForm):
    class Meta:
        model = Device
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Change the label of made_by to "Version"
        self.fields['made_by'].label = 'Version'

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    form = DeviceAdminForm

    list_display = ('device_ref', 'brand', 'model_name', 'available', 'is_featured', 'main_image_preview', 'version')
    list_filter = ('available', 'is_featured', DeviceTypeFilter_Admin)
    search_fields = ('brand', 'model_name', 'tags' , 'device_ref')
    
    inlines = [
        DeviceVariantInline,
        BodyInfoInline,
        DisplayInline,
        PlatformInline,
        MainCameraInline,
        SelfieCameraInline,
        SoundInline,
        ConnectivityInline,
        FeaturesInline,
        BatteryInline,
    ]
    readonly_fields = ('device_ref',)

    def version(self, obj):
        return obj.made_by

    version.short_description = 'Version'
    
    def main_image_preview(self, obj):
        """Display the main image from the first variant's first color stock."""
        first_variant = obj.variants.first()
        if first_variant:
            first_color_stock = first_variant.color_stocks.first()
            if first_color_stock and first_color_stock.image_url:
                return format_html(
                    '<img src="{}" style="width: 100px; height: 100px; object-fit: cover; border-radius: 8px; border: 2px solid #ddd; box-shadow: 0 2px 4px rgba(0,0,0,0.1);" />',
                    first_color_stock.image_url.url
                )
        return "No Image"
    main_image_preview.short_description = "Main Image"

@admin.register(ColorStock)
class ColorStockAdmin(admin.ModelAdmin):
    list_display = ('variant', 'name', 'stock', 'image_preview')
    list_filter = ('variant__device__device_ref', 'name')
    search_fields = ('variant__device__model_name', 'name')
    fields = ('variant', 'name', 'stock', 'image_url', 'image_preview')
    readonly_fields = ('image_preview',)

    ordering = ('-stock',)  # Default ordering by stock descending
    
    def image_preview(self, obj):
        """Display a preview of the color stock image."""
        if obj.image_url:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px; object-fit: contain; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);" />',
                obj.image_url.url
            )
        return "No Image Available"
    image_preview.short_description = "Image Preview"