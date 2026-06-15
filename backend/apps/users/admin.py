# apps/users/admin.py
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import ProviderProfile, CustomerProfile

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('email', 'username', 'password1', 'password2')

if not admin.site.is_registered(User):
    @admin.register(User)
    class CustomUserAdmin(UserAdmin):
        add_form = CustomUserCreationForm
        add_fieldsets = (
            (None, {
                'classes': ('wide',),
                'fields': ('email', 'username', 'password1', 'password2'),
            }),
        )
        
        list_display = ('email', 'username', 'get_roles', 'date_joined')
        list_filter = ('is_staff', 'is_active', 'is_customer', 'is_provider')
        search_fields = ('email', 'username', 'first_name', 'last_name')
        
        # For EDIT page - REMOVE created_at and updated_at from here
        fieldsets = (
            (None, {'fields': ('email', 'username', 'password')}),
            ('Personal info', {'fields': ('first_name', 'last_name')}),
            ('Roles', {'fields': ('is_customer', 'is_provider', 'has_completed_provider_onboarding')}),
            ('Marketplace Info', {
                'fields': ('phone_number', 'address', 'city', 'state', 'country', 'profile_picture'),
            }),
            ('Verification', {'fields': ('is_email_verified',)}),  # Added this
            ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
            ('Important dates', {'fields': ('last_login', 'date_joined')}),  # REMOVED created_at, updated_at
        )
        
        # Make auto-timestamp fields read-only
        readonly_fields = ('created_at', 'updated_at')
        
        def get_roles(self, obj):
            roles = []
            if obj.is_customer:
                roles.append('Customer')
            if obj.is_provider:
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