from django.contrib import admin
from .models import (
    Device_Brand,
    Category,
    Color,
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

# Admin Classes for Main Models
@admin.register(Device_Brand)
class DeviceBrandAdmin(admin.ModelAdmin):
    list_display = ('brand', 'image')
    search_fields = ('brand',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'image')
    search_fields = ('name',)

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'hex_code')
    search_fields = ('name',)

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
