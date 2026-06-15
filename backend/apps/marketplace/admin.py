# apps/marketplace/admin.py
from django.contrib import admin
from .models import Vertical, Category

@admin.register(Vertical)
class VerticalAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'is_active', 'categories_count')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('order', 'is_active')
    
    def categories_count(self, obj):
        return obj.categories.count()
    categories_count.short_description = 'Number of Categories'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'icon')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
    )

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'vertical', 'slug', 'is_active')
    list_filter = ('vertical', 'is_active')
    search_fields = ('name', 'description', 'vertical__name')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('vertical', 'name', 'slug', 'description')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )