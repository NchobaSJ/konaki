# apps/users/permissions.py
from rest_framework import permissions
from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsCustomer(BasePermission):
    """Allow access only to customers"""
    
    message = "Only customers can perform this action."
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_customer
    
    def has_object_permission(self, request, view, obj):
        return request.user.is_authenticated and request.user.is_customer


class IsProvider(BasePermission):
    """Allow access only to providers"""
    
    message = "Only service providers can perform this action."
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_provider
    
    def has_object_permission(self, request, view, obj):
        return request.user.is_authenticated and request.user.is_provider


class IsApprovedProvider(BasePermission):
    """Allow access only to approved providers"""
    
    message = "Your provider account needs to be approved first."
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated or not request.user.is_provider:
            return False
        
        if hasattr(request.user, 'provider_profile'):
            return request.user.provider_profile.is_approved
        return False
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated or not request.user.is_provider:
            return False
        
        if hasattr(request.user, 'provider_profile'):
            return request.user.provider_profile.is_approved
        return False


class IsVerifiedProvider(BasePermission):
    """Allow access only to verified providers (identity verified)"""
    
    message = "Your provider account needs to be verified first."
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated or not request.user.is_provider:
            return False
        
        if hasattr(request.user, 'provider_profile'):
            return request.user.provider_profile.is_verified
        return False


class IsJobOwner(BasePermission):
    """Allow access only to the customer who created the job"""
    
    message = "You can only modify your own job posts."
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # obj is a Job instance
        return obj.customer == request.user


class CanBidOnJob(BasePermission):
    """Providers can bid only if job matches their category"""
    
    message = "You can only bid on jobs in your service category."
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated or not request.user.is_provider:
            return False
        
        # Check if job is open for bidding
        if obj.status != 'open':
            self.message = "This job is no longer accepting bids."
            return False
        
        # Check if provider's category matches job category
        if hasattr(request.user, 'provider_profile'):
            provider_category = request.user.provider_profile.category
            if provider_category and provider_category == obj.category:
                return True
        
        return False


class IsAdminOrReadOnly(BasePermission):
    """Admins can do anything, others can only read"""
    
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff


class IsOwnerOrAdmin(BasePermission):
    """Object owners or admins can access"""
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_authenticated and request.user.is_staff:
            return True
        
        # Check if obj has user attribute
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'customer'):
            return obj.customer == request.user
        elif hasattr(obj, 'provider'):
            return obj.provider == request.user
        
        return False


class HasCompleteProviderProfile(BasePermission):
    """Provider must have complete profile to bid"""
    
    message = "Please complete your provider profile before bidding."
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated or not request.user.is_provider:
            return False
        
        if hasattr(request.user, 'provider_profile'):
            return request.user.provider_profile.is_complete()
        return False


class CanManageVerticals(BasePermission):
    """Staff with special permission can manage verticals"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        return request.user.is_staff or request.user.has_perm('marketplace.can_manage_verticals')


class CanModerateContent(BasePermission):
    """Moderators can approve/reject content"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        return (request.user.is_staff or 
                request.user.has_perm('jobs.can_approve_job') or
                request.user.has_perm('marketplace.can_moderate_categories'))