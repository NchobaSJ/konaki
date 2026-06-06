# apps/users/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from django.conf import settings

class User(AbstractUser):
    """
    Custom User Model for Marketplace
    """
    
    email = models.EmailField(unique=True)
    
    # Role flags
    is_customer = models.BooleanField(
        default=False,
        help_text="Designates whether the user can post jobs seeking services"
    )
    is_provider = models.BooleanField(
        default=False,
        help_text="Designates whether the user can bid on jobs and offer services"
    )
    
    # Track provider onboarding status
    has_completed_provider_onboarding = models.BooleanField(
        default=False,
        help_text="Whether user has filled the provider registration form"
    )
    
    # Contact information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be in format: '+260XXX...'"
    )
    phone_number = models.CharField(
        validators=[phone_regex], 
        max_length=17, 
        blank=True
    )
    
    # Location fields
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='Zambia')
    
    # Profile image
    profile_picture = models.ImageField(
        upload_to='profile_pics/', 
        null=True, 
        blank=True
    )
    
    # Verification status
    is_email_verified = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Fix the groups and permissions conflict
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_groups',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_permissions',
        related_query_name='custom_user',
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
    
    def __str__(self):
        roles = []
        if self.is_customer:
            roles.append('Customer')
        if self.is_provider:
            roles.append('Provider')
        role_str = ', '.join(roles) if roles else 'No role selected'
        return f"{self.email} ({role_str})"
    
    def get_full_name(self):
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.email
    
    def become_customer(self):
        if not self.is_customer:
            self.is_customer = True
            self.save()
            # Use get_or_create to avoid duplicate profiles
            CustomerProfile.objects.get_or_create(user=self)
            return True
        return False
    
    def become_provider(self):
        if not self.is_provider:
            if hasattr(self, 'provider_profile'):
                self.is_provider = True
                self.save()
                return True
            else:
                raise ValueError(
                    "Provider profile doesn't exist. "
                    "Please complete provider onboarding first."
                )
        return False
    
    def has_provider_profile(self):
        return hasattr(self, 'provider_profile')


# In apps/users/models.py, update the ProviderProfile class

class ProviderProfile(models.Model):
    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE, 
        related_name='provider_profile'
    )
    
    business_name = models.CharField(max_length=200)
    years_of_experience = models.PositiveIntegerField(default=0)
    
    # CHANGE THIS FIELD - from IntegerField to ForeignKey
    # OLD: category_id = models.IntegerField(null=True, blank=True)
    # NEW:
    category = models.ForeignKey(
        'marketplace.Category',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='providers',
        help_text="Main service category the provider offers"
    )
    
    business_registration_number = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    
    # Rest of the fields remain the same...
    is_verified = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    
    rating_avg = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    completed_jobs = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'provider_profiles'
    
    def __str__(self):
        return f"{self.business_name} - {self.user.email}"
    
    def is_complete(self):
        # Update to check proper ForeignKey
        return bool(self.business_name and self.category and self.years_of_experience > 0)
class CustomerProfile(models.Model):
    # Use string reference instead of settings.AUTH_USER_MODEL
    user = models.OneToOneField(
        'users.User',  # Changed from settings.AUTH_USER_MODEL
        on_delete=models.CASCADE, 
        related_name='customer_profile'
    )
    total_jobs_posted = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'customer_profiles'
    
    def __str__(self):
        return f"Customer: {self.user.email}"