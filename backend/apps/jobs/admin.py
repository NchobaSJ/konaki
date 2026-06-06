from django.contrib import admin

# Register your models here.
# apps/jobs/admin.py
from django.contrib import admin
from .models import Job

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'customer', 'category', 'starting_budget', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'description', 'customer__email')
    list_editable = ('status',)
    
    fieldsets = (
        ('Job Information', {
            'fields': ('customer', 'category', 'title', 'description')
        }),
        ('Budget & Location', {
            'fields': ('starting_budget', 'location', 'city')
        }),
        ('Timeline', {
            'fields': ('deadline', 'preferred_start_date')
        }),
        ('Status', {
            'fields': ('status', 'hired_provider')
        }),
    )