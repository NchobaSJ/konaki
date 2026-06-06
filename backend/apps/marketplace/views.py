from django.shortcuts import render

# Create your views here.
# apps/marketplace/views.py
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny # type: ignore
from django.shortcuts import get_object_or_404
from .models import Vertical, Category
from .serializers import VerticalSerializer, VerticalListSerializer, CategorySerializer


class VerticalListView(generics.ListAPIView):
    """
    GET: List all active verticals (main categories)
    
    Returns all verticals with their category counts.
    Use ?detailed=true to get full category details
    """
    permission_classes = [AllowAny]
    serializer_class = VerticalListSerializer
    
    def get_queryset(self):
        return Vertical.objects.filter(is_active=True)
    
    def get_serializer_class(self):
        # If detailed parameter is passed, return full serializer with categories
        if self.request.query_params.get('detailed', 'false').lower() == 'true':
            return VerticalSerializer
        return VerticalListSerializer


class VerticalDetailView(generics.RetrieveAPIView):
    """
    GET: Get details of a specific vertical including all its categories
    """
    permission_classes = [AllowAny]
    serializer_class = VerticalSerializer
    lookup_field = 'slug'
    
    def get_queryset(self):
        return Vertical.objects.filter(is_active=True)


class CategoryListView(generics.ListAPIView):
    """
    GET: List all categories, optionally filtered by vertical
    Use ?vertical_id=1 or ?vertical_slug=home-property-services
    """
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    
    def get_queryset(self):
        queryset = Category.objects.filter(is_active=True)
        
        # Filter by vertical ID
        vertical_id = self.request.query_params.get('vertical_id')
        if vertical_id:
            queryset = queryset.filter(vertical_id=vertical_id)
        
        # Filter by vertical slug
        vertical_slug = self.request.query_params.get('vertical_slug')
        if vertical_slug:
            queryset = queryset.filter(vertical__slug=vertical_slug)
        
        return queryset.select_related('vertical')


class CategoryDetailView(generics.RetrieveAPIView):
    """
    GET: Get details of a specific category
    """
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    
    def get_queryset(self):
        return Category.objects.filter(is_active=True)


class VerticalCategoriesView(generics.ListAPIView):
    """
    GET: Get all categories for a specific vertical
    """
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    
    def get_queryset(self):
        vertical_slug = self.kwargs.get('vertical_slug')
        vertical = get_object_or_404(Vertical, slug=vertical_slug, is_active=True)
        return Category.objects.filter(vertical=vertical, is_active=True)