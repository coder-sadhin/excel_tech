from django.contrib import admin
from django.db.models import Sum
from .models import (
    ColorStock,
    Device,
    DeviceVariant,
    DeviceImage,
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

class DeviceVariantInline(admin.StackedInline):
    model = DeviceVariant
    extra = 1
    inlines = [ColorStockInline]  # Add ColorStockInline here to manage color stock within variants

class DeviceImageInline(admin.TabularInline):
    model = DeviceImage
    extra = 1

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

@admin.register(DeviceVariant)
class DeviceVariantAdmin(admin.ModelAdmin):
    list_display = ('get_device_ref', 'device', 'ram', 'storage', 'price', 'total_stock')
    list_filter = ('device__device_ref',)
    search_fields = ('device__device_ref', 'device__model_name', 'ram', 'storage')
    inlines = [ColorStockInline]

    def get_device_ref(self, obj):
        """Display the device reference number."""
        return obj.device.device_ref
    get_device_ref.short_description = 'Device Ref'
    get_device_ref.admin_order_field = 'device__device_ref'  # Allows column to be sortable

    def total_stock(self, obj):
        """Display the total stock across all color stocks for this variant."""
        return obj.color_stocks.aggregate(total=Sum('stock'))['total'] or 0
    total_stock.short_description = 'Total Stock'

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('device_ref', 'brand', 'model_name', 'available', 'is_featured')
    list_filter = ('available', 'is_featured', 'device_type')
    search_fields = ('brand', 'model_name')
    inlines = [
        DeviceVariantInline,
        DeviceImageInline,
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

@admin.register(ColorStock)
class ColorStockAdmin(admin.ModelAdmin):
    list_display = ('variant', 'color', 'stock')
    list_filter = ('variant__device__device_ref', 'color')
    search_fields = ('variant__device__model_name', 'color')