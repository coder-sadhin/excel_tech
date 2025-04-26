from django.contrib import admin
from .models import Wallet, WalletTransaction, WalletTopUp

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')
    search_fields = ('user__username',)

@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'amount', 'created_at')
    list_filter = ('transaction_type', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at',)

@admin.register(WalletTopUp)
class WalletTopUpAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'payment_method', 'payment_status', 'created_at')
    list_filter = ('payment_method', 'payment_status', 'created_at')
    search_fields = ('user__username', 'mobile_account_number', 'reference_id', 'bank_name')
    readonly_fields = ('created_at',)

    fieldsets = (
        (None, {
            'fields': ('user', 'amount', 'payment_method', 'payment_status')
        }),
        ('Mobile Banking Details', {
            'fields': ('mobile_bank', 'mobile_account_number', 'reference_id')
        }),
        ('Bank Transfer Details', {
            'fields': ('bank_name', 'account_holder_name', 'bank_account_number', 'receipt_image')
        }),
        ('Metadata', {
            'fields': ('created_at',),
        }),
    )
