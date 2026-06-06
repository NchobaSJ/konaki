# apps/marketplace/serializers.py
from rest_framework import serializers
from .models import Vertical, Category


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for categories with basic info"""
    class Meta:
        model = Category
        fields = ['id', 'vertical', 'name', 'description', 'image', 'is_active']


class VerticalSerializer(serializers.ModelSerializer):
    """Serializer for verticals with their categories included"""
    categories = CategorySerializer(many=True, read_only=True)
    categories_count = serializers.IntegerField(source='categories.count', read_only=True)
    
    class Meta:
        model = Vertical
        fields = ['id', 'name', 'icon', 'order', 'is_active', 'categories_count', 'categories']


class VerticalListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list view (without all categories)"""
    categories_count = serializers.IntegerField(source='categories.count', read_only=True)
    
    class Meta:
        model = Vertical
        fields = ['id', 'name', 'slug', 'description', 'icon', 'order', 'is_active', 'categories_count']