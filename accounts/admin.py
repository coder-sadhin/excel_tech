from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    # Fields to display in the admin list view
    list_display = ('email', 'first_name', 'last_name', 'phone_number', 'is_staff', 'is_active')
    
    # Fields to filter by in the admin list view
    list_filter = ('is_staff', 'is_active', 'is_superuser')
    
    # Fields to search in the admin search bar
    search_fields = ('email', 'first_name', 'last_name', 'phone_number')
    
    # Fields to display in the admin detail view (add/edit form)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone_number')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    # Fields to display in the admin add form
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'phone_number', 'password1', 'password2', 'is_active', 'is_staff', 'is_superuser'),
        }),
    )
    
    # The field used for ordering in the admin list view
    ordering = ('email',)
    
    # Ensure the admin uses email instead of username for login
    filter_horizontal = ('groups', 'user_permissions',)

# Register the CustomUser model with the custom admin class
admin.site.register(CustomUser, CustomUserAdmin)