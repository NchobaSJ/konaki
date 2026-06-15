# apps/marketplace/models.py
from django.db import models
from django.utils.text import slugify

class Vertical(models.Model):
    """
    Main categories from your structure:
    - Home & Property Services
    - Freelancers & Professional Services
    - Event Services
    - Auto & Mechanical
    - Other Services
    """
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Fontawesome icon class")
    order = models.PositiveIntegerField(default=0, help_text="Display order")
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Vertical'
        verbose_name_plural = 'Verticals'
        permissions = [
            ("can_manage_verticals", "Can manage verticals (add/edit/delete/reorder)"),
            ("can_assign_verticals", "Can assign providers to verticals"),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Category(models.Model):
    """
    Sub-categories under each vertical
    Example: Under "Home & Property Services" → "Plumbing", "Electrical", etc.
    """
    vertical = models.ForeignKey(
        Vertical, 
        on_delete=models.CASCADE, 
        related_name='categories'
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField()
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['vertical', 'slug']
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['vertical', 'name']
        permissions = [
            ("can_moderate_categories", "Can approve/reject category suggestions"),
            ("can_merge_categories", "Can merge duplicate categories"),
            ("can_assign_providers_to_category", "Can assign providers to categories"),
        ]

    
    def __str__(self):
        return f"{self.vertical.name} - {self.name}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)