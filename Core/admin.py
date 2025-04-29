from django.contrib import admin
from Core.models import Category, Color, Brand, Coupon

@admin.register(Brand)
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


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        'code', 
        'discount_amount', 
        'discount_percentage', 
        'minimum_order_amount',
        'valid_from', 
        'valid_to', 
        'active',
    )
    list_filter = ('active', 'valid_from', 'valid_to')
    search_fields = ('code',)
    readonly_fields = ('created_at',)

    fieldsets = (
        (None, {
            'fields': ('code', 'discount_amount', 'discount_percentage', 'minimum_order_amount')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_to', 'active')
        }),
        ('Metadata', {
            'fields': ('created_at',),
        }),
    )

    def has_add_permission(self, request):
        return True  # You can create new coupons from admin

    def has_change_permission(self, request, obj=None):
        return True  # You can edit coupons

    def has_delete_permission(self, request, obj=None):
        return True  # You can delete coupons if needed