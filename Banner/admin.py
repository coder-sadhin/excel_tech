from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import BannerCarousel, BannerImage, BannerFeature, BannerStatistic


class BannerImageInline(admin.TabularInline):
    model = BannerImage
    extra = 1
    fields = ('image', 'image_preview', 'alt_text', 'link_url', 'order')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px; border-radius: 4px;" />',
                obj.image.url
            )
        return "No Image"
    image_preview.short_description = "Preview"


class BannerFeatureInline(admin.TabularInline):
    model = BannerFeature
    extra = 1
    fields = ('title', 'image', 'image_preview', 'link_url', 'order', 'is_active')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 60px; max-height: 60px; border-radius: 4px;" />',
                obj.image.url
            )
        return "No Image"
    image_preview.short_description = "Preview"


class BannerStatisticInline(admin.TabularInline):
    model = BannerStatistic
    extra = 1
    fields = ('title', 'image', 'image_preview', 'link_url', 'order', 'is_active')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 60px; max-height: 60px; border-radius: 4px;" />',
                obj.image.url
            )
        return "No Image"
    image_preview.short_description = "Preview"


@admin.register(BannerCarousel)
class BannerCarouselAdmin(admin.ModelAdmin):
    list_display = (
        'title', 
        'slug', 
        'is_active', 
        'button_text', 
        'images_count', 
        'features_count', 
        'statistics_count',
        'created_at'
    )
    list_filter = ('is_active', 'created_at', 'updated_at')
    search_fields = ('title', 'slug', 'button_text')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'is_active', 'button_text')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [BannerImageInline, BannerFeatureInline, BannerStatisticInline]
    
    def images_count(self, obj):
        count = obj.images.count()
        if count > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">{}</span>',
                count
            )
        return format_html('<span style="color: red;">0</span>')
    images_count.short_description = "Images"
    
    def features_count(self, obj):
        count = obj.features.filter(is_active=True).count()
        if count > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">{}</span>',
                count
            )
        return format_html('<span style="color: red;">0</span>')
    features_count.short_description = "Features"
    
    def statistics_count(self, obj):
        count = obj.statistics.filter(is_active=True).count()
        if count > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">{}</span>',
                count
            )
        return format_html('<span style="color: red;">0</span>')
    statistics_count.short_description = "Statistics"
    
    actions = ['make_active', 'make_inactive']
    
    def make_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f'{updated} banner carousel(s) were successfully marked as active.'
        )
    make_active.short_description = "Mark selected banners as active"
    
    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'{updated} banner carousel(s) were successfully marked as inactive.'
        )
    make_inactive.short_description = "Mark selected banners as inactive"


@admin.register(BannerImage)
class BannerImageAdmin(admin.ModelAdmin):
    list_display = (
        'banner', 
        'image_preview', 
        'alt_text', 
        'order', 
        'has_link', 
        'created_at'
    )
    list_filter = ('banner', 'created_at')
    search_fields = ('banner__title', 'alt_text')
    list_editable = ('order',)
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Image Information', {
            'fields': ('banner', 'image', 'image_preview', 'alt_text')
        }),
        ('Settings', {
            'fields': ('link_url', 'order')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 150px; max-height: 150px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);" />',
                obj.image.url
            )
        return "No Image"
    image_preview.short_description = "Image Preview"
    
    def has_link(self, obj):
        if obj.link_url:
            return format_html(
                '<span style="color: green;">✓ Yes</span>'
            )
        return format_html('<span style="color: red;">✗ No</span>')
    has_link.short_description = "Has Link"


@admin.register(BannerFeature)
class BannerFeatureAdmin(admin.ModelAdmin):
    list_display = (
        'banner', 
        'title', 
        'image_preview', 
        'order', 
        'is_active', 
        'has_link',
        'created_at'
    )
    list_filter = ('banner', 'is_active', 'created_at')
    search_fields = ('banner__title', 'title')
    list_editable = ('order', 'is_active')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Feature Information', {
            'fields': ('banner', 'title', 'image', 'image_preview')
        }),
        ('Settings', {
            'fields': ('link_url', 'order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px; border-radius: 6px;" />',
                obj.image.url
            )
        return "No Image"
    image_preview.short_description = "Preview"
    
    def has_link(self, obj):
        if obj.link_url:
            return format_html(
                '<span style="color: green;">✓ Yes</span>'
            )
        return format_html('<span style="color: red;">✗ No</span>')
    has_link.short_description = "Has Link"
    
    actions = ['make_active', 'make_inactive']
    
    def make_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f'{updated} feature(s) were successfully marked as active.'
        )
    make_active.short_description = "Mark selected features as active"
    
    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'{updated} feature(s) were successfully marked as inactive.'
        )
    make_inactive.short_description = "Mark selected features as inactive"


@admin.register(BannerStatistic)
class BannerStatisticAdmin(admin.ModelAdmin):
    list_display = (
        'banner', 
        'title', 
        'image_preview', 
        'order', 
        'is_active', 
        'has_link',
        'created_at'
    )
    list_filter = ('banner', 'is_active', 'created_at')
    search_fields = ('banner__title', 'title')
    list_editable = ('order', 'is_active')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Statistic Information', {
            'fields': ('banner', 'title', 'image', 'image_preview')
        }),
        ('Settings', {
            'fields': ('link_url', 'order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px; border-radius: 6px;" />',
                obj.image.url
            )
        return "No Image"
    image_preview.short_description = "Preview"
    
    def has_link(self, obj):
        if obj.link_url:
            return format_html(
                '<span style="color: green;">✓ Yes</span>'
            )
        return format_html('<span style="color: red;">✗ No</span>')
    has_link.short_description = "Has Link"
    
    actions = ['make_active', 'make_inactive']
    
    def make_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f'{updated} statistic(s) were successfully marked as active.'
        )
    make_active.short_description = "Mark selected statistics as active"
    
    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'{updated} statistic(s) were successfully marked as inactive.'
        )
    make_inactive.short_description = "Mark selected statistics as inactive"


# Customize admin site header and title
admin.site.site_header = "Excel Tech Banner Management"
admin.site.site_title = "Banner Admin"
admin.site.index_title = "Banner Management Dashboard"