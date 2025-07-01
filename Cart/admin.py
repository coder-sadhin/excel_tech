from django.contrib import admin

from Cart.models import CartItem, Cart

# Register your models here.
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
    list_display = ('user', 'total_price', 'coupon', 'discount')
    readonly_fields = ('total_price',)
    search_fields = ('user__username',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product',  'quantity', 'unit_price', 'total_price')
    autocomplete_fields = []