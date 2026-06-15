# apps/marketplace/permissions.py
from rest_framework import permissions

class CanViewCategory(permissions.BasePermission):
    """Anyone can view active categories"""
    
    def has_permission(self, request, view):
        # GET requests are always allowed
        if request.method == 'GET':
            return True
        
        # Only staff can modify
        return request.user.is_authenticated and request.user.is_staff


class CanManageCategory(permissions.BasePermission):
    """Staff or category managers can manage categories"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Staff can manage
        if request.user.is_staff:
            return True
        
        # Users with specific permission
        return request.user.has_perm('marketplace.can_manage_category')
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        if request.user.is_staff:
            return True
        
        # Check if user is assigned to manage this specific category
        if hasattr(request.user, 'managed_categories'):
            return obj in request.user.managed_categories.all()
        
        return False


class CanViewProviderCategory(permissions.BasePermission):
    """Providers can only see categories in their service area"""
    
    def has_permission(self, request, view):
        # GET is allowed for everyone
        if request.method == 'GET':
            return True
        
        return request.user.is_authenticated and request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        # Staff see everything
        if request.user.is_authenticated and request.user.is_staff:
            return True
        
        # Providers see only their category
        if (request.user.is_authenticated and 
            request.user.is_provider and 
            hasattr(request.user, 'provider_profile')):
            
            provider_category = request.user.provider_profile.category
            if provider_category == obj:
                return True
        
        return False