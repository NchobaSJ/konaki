# apps/bidding/permissions.py
from rest_framework import permissions

class CanPlaceBid(permissions.BasePermission):
    """Providers can place bids, but not on their own jobs"""
    
    message = "You cannot bid on your own job posting."
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_provider
    
    def has_object_permission(self, request, view, obj):
        # obj is a Bid instance
        # Can't bid on your own job as a customer
        if obj.job.customer == request.user:
            return False
        return True


class IsBidOwner(permissions.BasePermission):
    """Only the provider who made the bid can modify it"""
    
    def has_object_permission(self, request, view, obj):
        return obj.provider == request.user


class IsJobOwnerForBid(permissions.BasePermission):
    """Only the customer who posted the job can accept/reject bids"""
    
    def has_object_permission(self, request, view, obj):
        return obj.job.customer == request.user


class CanAcceptBid(permissions.BasePermission):
    """Customer can accept bid if job is still open"""
    
    message = "You can only accept bids on open jobs."
    
    def has_object_permission(self, request, view, obj):
        # Check if user is job owner
        if obj.job.customer != request.user:
            return False
        
        # Check if bid can be accepted
        return obj.can_be_accepted


class CanWithdrawBid(permissions.BasePermission):
    """Provider can withdraw their pending bids"""
    
    def has_object_permission(self, request, view, obj):
        return obj.provider == request.user and obj.can_be_withdrawn