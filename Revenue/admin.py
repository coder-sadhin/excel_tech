from django.contrib import admin
from django.utils.html import format_html
from .models import Revenue, RevenueRecord, SequentialNum

@admin.register(Revenue)
class RevenueAdmin(admin.ModelAdmin):
    list_display = ('year_month', 'formatted_total_sell', 'formatted_original_total', 'formatted_total_discount', 'formatted_total_profit')
    list_filter = ('year', 'month')
    search_fields = ('year', 'month')
    ordering = ('-year', '-month')
    list_per_page = 20
    date_hierarchy = 'created_at'

    def year_month(self, obj):
        formatted_month = f"{obj.month:02d}"  # Pre-format month as zero-padded string
        return format_html('<span style="font-weight: bold; color: #2c3e50;">{}-{}</span>', obj.year, formatted_month)
    year_month.short_description = 'Year-Month'

    def formatted_total_sell(self, obj):
        return format_html('<span style="color: #27ae60; font-weight: bold; background: #e8f5e9; padding: 3px 8px; border-radius: 5px;">৳{}</span>', obj.total_sell or 0)
    formatted_total_sell.short_description = 'Total Sell'

    def formatted_original_total(self, obj):
        return format_html('<span style="color: #2980b9; background: #e3f2fd; padding: 3px 8px; border-radius: 5px;">৳{}</span>', obj.original_total or 0)
    formatted_original_total.short_description = 'Original Total'

    def formatted_total_discount(self, obj):
        return format_html('<span style="color: #c0392b; background: #fdedec; padding: 3px 8px; border-radius: 5px;">৳{}</span>', obj.total_discount or 0)
    formatted_total_discount.short_description = 'Total Discount'

    def formatted_total_profit(self, obj):
        return format_html('<span style="color: #219653; font-weight: bold; background: #e8f5e9; padding: 3px 8px; border-radius: 5px;">৳{}</span>', obj.total_profit or 0)
    formatted_total_profit.short_description = 'Total Profit'

@admin.register(RevenueRecord)
class RevenueRecordAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'product_name', 'product_type', 'formatted_selling_price', 'formatted_profit', 'created_at', 'profit_status')
    list_filter = ('created_at', 'content_type')
    search_fields = ('product_name', 'reference_number')
    ordering = ('-created_at',)
    readonly_fields = ('reference_number', 'created_at', 'updated_at')
    list_per_page = 20
    date_hierarchy = 'created_at'

    def formatted_selling_price(self, obj):
        return format_html('<span style="color: #2980b9; background: #e3f2fd; padding: 3px 8px; border-radius: 5px;">৳{}</span>', obj.selling_price or 0)
    formatted_selling_price.short_description = 'Selling Price'

    def formatted_profit(self, obj):
        return format_html('<span style="color: #219653; font-weight: bold; background: #e8f5e9; padding: 3px 8px; border-radius: 5px;">৳{}</span>', obj.profit or 0)
    formatted_profit.short_description = 'Profit'

    def profit_status(self, obj):
        color = '#219653' if obj.profit and obj.profit > 0 else '#c0392b'
        text = 'Profitable' if obj.profit and obj.profit > 0 else 'Loss/Neutral'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 12px; font-size: 12px;">{}</span>',
            color, text
        )
    profit_status.short_description = 'Profit Status'