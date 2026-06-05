# apps/users/admin.py - Fixed version
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from .models import ProviderProfile, CustomerProfile

User = get_user_model()

# Only register if not already registered
if not admin.site.is_registered(User):
    @admin.register(User)
    class CustomUserAdmin(UserAdmin):
        list_display = ('email', 'username', 'get_roles', 'date_joined')  # Changed from 'created_at'
        list_filter = ('is_staff', 'is_active')  # Removed is_customer and is_provider
        search_fields = ('email', 'username', 'first_name', 'last_name')
        
        fieldsets = UserAdmin.fieldsets + (
            ('Marketplace Info', {
                'fields': ('phone_number', 'address', 'city', 'country', 'profile_picture'),
            }),
        )
        
        def get_roles(self, obj):
            """Get user roles safely"""
            roles = []
            if hasattr(obj, 'is_customer') and obj.is_customer:
                roles.append('Customer')
            if hasattr(obj, 'is_provider') and obj.is_provider:
                roles.append('Provider')
            return ', '.join(roles) if roles else 'No role'
        get_roles.short_description = 'Roles'

# Register ProviderProfile
@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'is_approved', 'rating_avg')
    list_filter = ('is_approved', 'is_verified', 'is_available')
    search_fields = ('business_name', 'user__email')
    actions = ['approve_providers']
    
    def approve_providers(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f"{queryset.count()} providers approved")
    approve_providers.short_description = "Approve selected providers"

# Register CustomerProfile
@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_jobs_posted')
    search_fields = ('user__email',)