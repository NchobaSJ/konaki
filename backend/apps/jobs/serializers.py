# apps/jobs/serializers.py
from rest_framework import serializers # pyright: ignore[reportMissingImports]
from .models import Job
from apps.marketplace.models import Category

class JobSerializer(serializers.ModelSerializer):
    customer_email = serializers.EmailField(source='customer.email', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'description', 'starting_budget',
            'location', 'city', 'status', 'deadline',
            'preferred_start_date', 'created_at', 'updated_at',
            'customer', 'customer_email', 'category', 'category_name', 'category_slug'
        ]
        read_only_fields = ['customer', 'created_at', 'updated_at', 'status']

class CreateJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = [
            'category', 'title', 'description', 'starting_budget',
            'location', 'city', 'deadline', 'preferred_start_date'
        ]
    
    def validate_category(self, value):
        if not value.is_active:
            raise serializers.ValidationError("This category is not active")
        return value