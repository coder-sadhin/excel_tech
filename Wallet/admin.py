from django.contrib import admin
from django.utils.html import format_html
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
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

    def send_status_email(self, topup, status):
        """Send email notification to user about status change"""
        try:
            # Check if user has email
            if not topup.user.email:
                print(f"User {topup.user.username} has no email address")
                return False
                
            if status == 'verified':
                subject = f'Wallet Top-up Approved - ৳{topup.amount}'
                template_name = 'emails/topup_approved.html'
            else:  # rejected
                subject = f'Wallet Top-up Rejected - ৳{topup.amount}'
                template_name = 'emails/topup_rejected.html'
            
            # Create email context
            email_context = {
                'user': topup.user,
                'topup': topup,
                'amount': topup.amount,
                'payment_method': topup.get_payment_method_display(),
                'reference_id': topup.reference_id or topup.transaction_reference,
                'site_name': 'Excel Tech',
                'status': status,
            }
            
            # Render HTML email template
            html_message = render_to_string(template_name, email_context)
            plain_message = strip_tags(html_message)
            
            # Send email
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[topup.user.email],
                html_message=html_message,
                fail_silently=False,
            )
            
            # Log success
            print(f"Status email sent successfully to {topup.user.email} for topup {topup.id} - Status: {status}")
            return True
            
        except Exception as e:
            # Log the full error for debugging
            print(f"Failed to send status email to {topup.user.email}: {str(e)}")
            print(f"Error type: {type(e).__name__}")
            # Don't raise the exception to prevent admin action from failing
            return False

    def verify_topups(self, request, queryset):
        verified_count = 0
        email_sent_count = 0
        
        for topup in queryset.filter(payment_status='pending'):
            try:
                # Verify the topup first
                topup.verify(user=request.user)
                verified_count += 1
                
                # Try to send email
                if self.send_status_email(topup, 'verified'):
                    email_sent_count += 1
                    
            except Exception as e:
                self.message_user(request, f"Error verifying topup {topup.id}: {str(e)}", level='ERROR')
        
        if verified_count > 0:
            message = f"{verified_count} top-up(s) have been verified."
            if email_sent_count > 0:
                message += f" {email_sent_count} email notification(s) sent successfully."
            if email_sent_count < verified_count:
                message += f" {verified_count - email_sent_count} email(s) failed to send."
            self.message_user(request, message)
        else:
            self.message_user(request, "No pending top-ups were found to verify.")
            
    verify_topups.short_description = "Verify selected top-ups"

    def reject_topups(self, request, queryset):
        rejected_count = 0
        email_sent_count = 0
        
        for topup in queryset.filter(payment_status='pending'):
            try:
                # Reject the topup first
                topup.reject(user=request.user)
                rejected_count += 1
                
                # Try to send email
                if self.send_status_email(topup, 'rejected'):
                    email_sent_count += 1
                    
            except Exception as e:
                self.message_user(request, f"Error rejecting topup {topup.id}: {str(e)}", level='ERROR')
        
        if rejected_count > 0:
            message = f"{rejected_count} top-up(s) have been rejected."
            if email_sent_count > 0:
                message += f" {email_sent_count} email notification(s) sent successfully."
            if email_sent_count < rejected_count:
                message += f" {rejected_count - email_sent_count} email(s) failed to send."
            self.message_user(request, message)
        else:
            self.message_user(request, "No pending top-ups were found to reject.")
            
    reject_topups.short_description = "Reject selected top-ups"