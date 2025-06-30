# from django.contrib import admin
# from .models import Wallet, WalletTransaction, WalletTopUp

# @admin.register(Wallet)
# class WalletAdmin(admin.ModelAdmin):
#     list_display = ('user', 'balance')
#     search_fields = ('user__username',)

# @admin.register(WalletTransaction)
# class WalletTransactionAdmin(admin.ModelAdmin):
#     list_display = ('user', 'transaction_type', 'amount', 'created_at')
#     list_filter = ('transaction_type', 'created_at')
#     search_fields = ('user__username',)
#     readonly_fields = ('created_at',)

# @admin.register(WalletTopUp)
# class WalletTopUpAdmin(admin.ModelAdmin):
#     list_display = ('user', 'amount', 'payment_method', 'payment_status', 'created_at')
#     list_filter = ('payment_method', 'payment_status', 'created_at')
#     search_fields = ('user__username', 'mobile_account_number', 'reference_id', 'bank_name')
#     readonly_fields = ('created_at',)

#     fieldsets = (
#         (None, {
#             'fields': ('user', 'amount', 'payment_method', 'payment_status')
#         }),
#         ('Mobile Banking Details', {
#             'fields': ('mobile_bank', 'mobile_account_number', 'reference_id')
#         }),
#         ('Bank Transfer Details', {
#             'fields': ('bank_name', 'account_holder_name', 'bank_account_number', 'receipt_image')
#         }),
#         ('Metadata', {
#             'fields': ('created_at',),
#         }),
#     )

from django.contrib import admin
from django.utils.html import format_html
from .models import Wallet, WalletTransaction, WalletTopUp


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')
    search_fields = ('user__username', 'balance')
    ordering = ('user__username',)
    fieldsets = (
        (None, {
            'fields': ('user', 'balance')
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'user', 'wallet', 'transaction_type', 'amount', 'status', 'created_at')
    list_filter = ('transaction_type', 'status', 'created_at')
    search_fields = ('user__username', 'wallet__user__username', 'transaction_id', 'amount')
    ordering = ('-created_at',)
    readonly_fields = ('transaction_id', 'created_at', 'updated_at', 'created_by', 'updated_by')
    fieldsets = (
        (None, {
            'fields': ('wallet', 'user', 'transaction_type', 'amount', 'status', 'transaction_id')
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('wallet', 'user')


@admin.register(WalletTopUp)
class WalletTopUpAdmin(admin.ModelAdmin):
    list_display = ('user', 'wallet', 'amount', 'payment_method', 'payment_status', 'receipt_image_thumbnail', 'created_at')
    list_filter = ('payment_method', 'payment_status', 'created_at')
    search_fields = ('user__username', 'wallet__user__username', 'amount', 'transaction_reference')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'updated_by', 'transaction')
    fieldsets = (
        (None, {
            'fields': ('user', 'wallet', 'amount', 'payment_method', 'payment_status', 'transaction')
        }),
        ('Mobile Banking Details', {
            'fields': ('mobile_bank', 'mobile_account_number', 'reference_id'),
            'classes': ('collapse',)
        }),
        ('Bank Transfer Details', {
            'fields': ('bank_name', 'account_holder_name', 'bank_account_number'),
            'classes': ('collapse',)
        }),
        ('Receipt', {
            'fields': ('receipt_image', 'transaction_reference')
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    actions = ['verify_topups', 'reject_topups']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'wallet', 'transaction')

    def receipt_image_thumbnail(self, obj):
        if obj.receipt_image:
            return format_html('<img src="{}" style="max-height: 50px;" />', obj.receipt_image.url)
        return "-"
    receipt_image_thumbnail.short_description = "Receipt Image"

    def verify_topups(self, request, queryset):
        for topup in queryset.filter(payment_status='pending'):
            topup.verify(user=request.user)
        self.message_user(request, "Selected top-ups have been verified.")
    verify_topups.short_description = "Verify selected top-ups"

    def reject_topups(self, request, queryset):
        for topup in queryset.filter(payment_status='pending'):
            topup.reject(user=request.user)
        self.message_user(request, "Selected top-ups have been rejected.")
    reject_topups.short_description = "Reject selected top-ups"