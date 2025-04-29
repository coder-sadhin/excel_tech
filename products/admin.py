from django.contrib import admin
from .models import (
    Cart,
    CartItem,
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
class ColorStockInline(admin.TabularInline):  # or admin.StackedInline
    model = ColorStock
    extra = 1
    min_num = 0
    can_delete = True

class DeviceVariantInline(admin.StackedInline):
    model = DeviceVariant
    extra = 1  # Number of empty forms to display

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
    list_display = ('device__device_ref', 'device', 'ram', 'storage', 'price')
    inlines = [ColorStockInline]
    list_filter = ('device__device_ref',)  # Adds a filter by Device ID in the right sidebar
    search_fields = ('device__device_ref', 'device__model_name')

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('device_ref', 'brand', 'model_name', 'available', 'is_featured')
    list_filter = ('available', 'is_featured', 'device_type')
    search_fields = ('brand', 'model_name')
    inlines = [
        DeviceVariantInline,  # This will display DeviceVariants under Device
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

class CartItemInline(admin.TabularInline):
    model = CartItem
    readonly_fields = ('product', 'variant', 'color', 'quantity', 'price', 'total_price')
    extra = 0  # Don't show extra empty rows

    @admin.display(description='Price')
    def price(self, obj):
        return obj.price

    @admin.display(description='Total Price')
    def total_price(self, obj):
        return obj.total_price


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at', 'item_count')
    inlines = [CartItemInline]

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Number of Items'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'variant', 'color', 'quantity', 'price', 'total_price')
    list_filter = ('cart', 'product', 'variant', 'color')
    search_fields = ('cart__user__username', 'product__model_name', 'variant__sku')

    readonly_fields = ('price', 'total_price')

    @admin.display(description='Price')
    def price(self, obj):
        return obj.price

    @admin.display(description='Total Price')
    def total_price(self, obj):
        return obj.total_price