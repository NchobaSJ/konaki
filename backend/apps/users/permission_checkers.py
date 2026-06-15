# apps/users/permission_checkers.py
from functools import wraps
from django.core.exceptions import PermissionDenied

def check_user_role(required_role):
    """Decorator to check user role"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                raise PermissionDenied("Authentication required")
            
            if required_role == 'customer' and not request.user.is_customer:
                raise PermissionDenied("Customer role required")
            
            if required_role == 'provider' and not request.user.is_provider:
                raise PermissionDenied("Provider role required")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_permission(permission_name):
    """Decorator to check specific permission"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.has_perm(permission_name):
                raise PermissionDenied(f"Missing required permission: {permission_name}")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# Usage in function-based views
@check_user_role('customer')
def post_job(request):
    # Only customers can access
    pass

@require_permission('jobs.can_approve_job')
def approve_job(request, job_id):
    # Only users with approve permission can access
    pass