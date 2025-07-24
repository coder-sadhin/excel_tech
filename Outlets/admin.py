from django.contrib import admin
from django.utils.html import format_html
from .models import OutletModalImage

@admin.register(OutletModalImage)
class OutletModalImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'image_preview', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title']
    readonly_fields = ['created_at', 'updated_at', 'image_preview']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'is_active')
        }),
        ('Image', {
            'fields': ('image', 'image_preview')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        """Display image preview in admin"""
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px; border-radius: 8px;" />',
                obj.image.url
            )
        return "No image"
    image_preview.short_description = "Image Preview"
    
    def save_model(self, request, obj, form, change):
        """Ensure only one modal is active at a time"""
        if obj.is_active:
            # Deactivate all other modals
            OutletModalImage.objects.exclude(pk=obj.pk).update(is_active=False)
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """Order by creation date (newest first)"""
        return super().get_queryset(request).order_by('-created_at')