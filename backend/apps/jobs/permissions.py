# apps/jobs/permissions.py
from rest_framework import permissions

class JobPermissionMixin:
    """Mixin for job-related permissions"""
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated(), IsCustomer()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsJobOwner()]
        elif self.action == 'bid':
            return [permissions.IsAuthenticated(), IsProvider(), HasCompleteProviderProfile(), CanBidOnJob()]
        elif self.action == 'my_jobs':
            return [permissions.IsAuthenticated(), IsCustomer()]
        elif self.action == 'available_jobs':
            return [permissions.IsAuthenticated(), IsProvider()]
        return super().get_permissions()


# Individual permission classes for jobs
class CanViewJob(permissions.BasePermission):
    """Anyone can view open jobs, owners see all their jobs"""
    
    def has_object_permission(self, request, view, obj):
        # Open jobs are public
        if obj.status == 'open':
            return True
        
        # Job owners can see their jobs regardless of status
        if request.user.is_authenticated and obj.customer == request.user:
            return True
        
        # Assigned provider can see the job
        if (request.user.is_authenticated and 
            request.user.is_provider and 
            obj.hired_provider == request.user):
            return True
        
        # Staff can see all jobs
        if request.user.is_authenticated and request.user.is_staff:
            return True
        
        return False


class CanEditJob(permissions.BasePermission):
    """Only job owners and staff can edit jobs"""
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Job owner can edit
        if obj.customer == request.user:
            return True
        
        # Staff can edit
        if request.user.is_staff:
            return True
        
        return False


class CanDeleteJob(permissions.BasePermission):
    """Only job owners can delete (staff can't delete, only archive)"""
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Only the customer who posted can delete
        return obj.customer == request.user


class CanCloseJob(permissions.BasePermission):
    """Customer or assigned provider can close/completed job"""
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Customer who posted can close
        if obj.customer == request.user:
            return True
        
        # Assigned provider can mark as complete
        if (request.user.is_provider and 
            obj.hired_provider == request.user and 
            obj.status == 'in_progress'):
            return True
        
        return False