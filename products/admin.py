from django.contrib import admin

from .models import (
    Device_Brand, Category, Color, Device, DeviceVariant, DeviceImage,
    NetworkInfo, BodyInfo, Display, Platform, Memory, MainCamera, SelfieCamera,
    Sound, Connectivity, Features, Battery, ExpertRating, DeviceDescription
)

# Individual (standalone) models
@admin.register(Device_Brand)
class DeviceBrandAdmin(admin.ModelAdmin):
    list_display = ('brand',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'delivery_cost')

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'hex_code')

# Inlines for all child models of Device
class DeviceImageInline(admin.TabularInline):
    model = DeviceImage
    extra = 1

class MemoryInline(admin.StackedInline):
    model = Memory
    extra = 0
    max_num = 1

class DeviceVariantInline(admin.TabularInline):
    model = DeviceVariant
    extra = 1
    inlines = [MemoryInline] 

class NetworkInfoInline(admin.StackedInline):
    model = NetworkInfo
    extra = 0
    max_num = 1

class BodyInfoInline(admin.StackedInline):
    model = BodyInfo
    extra = 0
    max_num = 1

class DisplayInline(admin.StackedInline):
    model = Display
    extra = 0
    max_num = 1

class PlatformInline(admin.StackedInline):
    model = Platform
    extra = 0
    max_num = 1

class MainCameraInline(admin.StackedInline):
    model = MainCamera
    extra = 0
    max_num = 1

class SelfieCameraInline(admin.StackedInline):
    model = SelfieCamera
    extra = 0
    max_num = 1

class SoundInline(admin.StackedInline):
    model = Sound
    extra = 0
    max_num = 1

class ConnectivityInline(admin.StackedInline):
    model = Connectivity
    extra = 0
    max_num = 1

class FeaturesInline(admin.StackedInline):
    model = Features
    extra = 0
    max_num = 1

class BatteryInline(admin.StackedInline):
    model = Battery
    extra = 0
    max_num = 1

class ExpertRatingInline(admin.StackedInline):
    model = ExpertRating
    extra = 0
    max_num = 1

class DeviceDescriptionInline(admin.StackedInline):
    model = DeviceDescription
    extra = 0
    max_num = 1


# Main Device admin
@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('device_ref', 'brand', 'model_name', 'available')
    search_fields = ('model_name', 'device_ref')
    list_filter = ('brand', 'available', 'device_type')
    inlines = [
        DeviceImageInline,
        DeviceVariantInline,
        NetworkInfoInline,
        BodyInfoInline,
        DisplayInline,
        PlatformInline,
        MainCameraInline,
        SelfieCameraInline,
        SoundInline,
        ConnectivityInline,
        FeaturesInline,
        BatteryInline,
        ExpertRatingInline,
        DeviceDescriptionInline,
    ]

# Customize admin branding
admin.site.site_header = "Device Admin"
admin.site.site_title = "Device Admin Portal"
admin.site.index_title = "Manage Devices Easily"
