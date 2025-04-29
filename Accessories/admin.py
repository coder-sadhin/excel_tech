from django.contrib import admin
from .models import Accessorise, AccessoriseImage, AFeatures


class FeaturesInline(admin.StackedInline):
    model = AFeatures
    can_delete = False
    verbose_name_plural = 'Features'
    fk_name = 'accessorise'


class AccessoriseImageInline(admin.TabularInline):
    model = AccessoriseImage
    extra = 1
    verbose_name_plural = 'Images'


@admin.register(Accessorise)
class AccessoriseAdmin(admin.ModelAdmin):
    list_display = ('device_ref', 'name', 'brand_and_model', 'price', 'available', 'is_featured')
    list_filter = ('available', 'is_featured', 'device_type', 'colors')
    search_fields = ('name', 'device_ref', 'features__brand', 'features__model')
    prepopulated_fields = {'device_ref': ('name',)}
    inlines = [FeaturesInline, AccessoriseImageInline]
    fieldsets = (
        (None, {
            'fields': ('device_ref', 'name', 'description')
        }),
        ('Pricing & Availability', {
            'fields': ('price', 'profit_margin', 'delivery_cost', 'discount', 'available', 'is_featured')
        }),
        ('Category & Colors', {
            'fields': ('device_type', 'colors')
        }),
    )

    def brand_and_model(self, obj):
        if hasattr(obj, 'features'):
            return f"{obj.features.brand} {obj.features.model}"
        return "-"
    brand_and_model.short_description = 'Brand & Model'


@admin.register(AFeatures)
class FeaturesAdmin(admin.ModelAdmin):
    list_display = ('accessorise', 'brand', 'model', 'warranty', 'weight')
    search_fields = ('brand', 'model', 'accessorise__name')
    list_filter = ('brand',)
    raw_id_fields = ('accessorise',)
    fieldsets = (
        ('Device Info', {
            'fields': ('accessorise', 'brand', 'model', 'made_by')  # <-- keep it here
        }),
        ('Physical Specs', {
            'fields': ('weight', 'dimensions')  # <-- remove 'made_by'
        }),
        ('Battery & Charging', {
            'fields': ('battery', 'charging_port', 'Charging', 'charging_time', 'working_time')
        }),
        ('Display & Performance', {
            'fields': ('display', 'resolution', 'os', 'processor', 'memory', 'connectivity', 'sensors')
        }),
        ('Warranty & Other Info', {
            'fields': ('warranty', 'other_info')
        }),
    )


@admin.register(AccessoriseImage)
class AccessoriseImageAdmin(admin.ModelAdmin):
    list_display = ('accessorise', 'image_preview')
    raw_id_fields = ('accessorise',)
    
    def image_preview(self, obj):
        if obj.image_url:
            return f'<img src="{obj.image_url.url}" style="max-height: 100px;">'
        return "-"
    image_preview.allow_tags = True
    image_preview.short_description = 'Preview'