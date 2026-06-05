# apps/users/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializers import (
    BecomeCustomerSerializer,
    ProviderOnboardingSerializer,
    ActivateProviderSerializer,
    ProviderProfileSerializer,
    CustomerProfileSerializer,
    CustomUserSerializer,
)


class BecomeCustomerView(APIView):
    """
    POST: User becomes a customer
    No form needed - just a button click
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Check if already a customer
        if request.user.is_customer:
            return Response(
                {
                    'message': 'You are already a customer',
                    'role': 'customer'
                },
                status=status.HTTP_200_OK
            )
        
        serializer = BecomeCustomerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        
        # Get the created profile
        profile = request.user.customer_profile
        profile_data = CustomerProfileSerializer(profile).data
        
        return Response({
            'message': 'Welcome! You are now a customer.',
            'role': 'customer',
            'can_post_jobs': True,
            'profile': profile_data
        }, status=status.HTTP_200_OK)


class ProviderOnboardingView(APIView):
    """
    GET: Check if onboarding is needed, return form fields
    POST: Submit provider registration form
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Check provider onboarding status"""
        if hasattr(request.user, 'provider_profile'):
            # User already has profile
            profile = request.user.provider_profile
            profile_data = ProviderProfileSerializer(profile).data
            
            return Response({
                'needs_onboarding': False,
                'message': 'You already have a provider profile.',
                'profile_exists': True,
                'is_provider_active': request.user.is_provider,
                'profile': profile_data,
                'next_step': (
                    'POST /api/v1/auth/activate-provider/ to start offering services'
                    if not request.user.is_provider 
                    else 'You are already an active provider'
                )
            })
        
        # User needs to onboard
        # Get categories for the form dropdown
        from apps.marketplace.models import Category
        categories = Category.objects.filter(is_active=True).values('id', 'name', 'vertical__name')
        
        return Response({
            'needs_onboarding': True,
            'message': 'Please complete the provider registration form',
            'form_fields': {
                'required': ['business_name', 'category_id', 'years_of_experience'],
                'optional': ['business_registration_number', 'bio']
            },
            'categories': list(categories),
            'example': {
                'business_name': 'John\'s Plumbing Services',
                'category_id': 1,
                'years_of_experience': 5,
                'business_registration_number': 'REG123456',
                'bio': 'Expert plumber with 5 years experience'
            }
        })
    
    def post(self, request):
        """Submit provider onboarding form"""
        # Check if profile already exists
        if hasattr(request.user, 'provider_profile'):
            return Response(
                {
                    'error': 'Provider profile already exists',
                    'message': 'You already completed onboarding'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = ProviderOnboardingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        provider_profile = serializer.save(user=request.user)
        
        profile_data = ProviderProfileSerializer(provider_profile).data
        
        return Response({
            'message': 'Provider profile created successfully!',
            'profile': profile_data,
            'next_step': 'POST /api/v1/auth/activate-provider/ to activate your provider role',
            'activation_required': True
        }, status=status.HTTP_201_CREATED)


class ActivateProviderView(APIView):
    """
    POST: Activate provider role (after profile exists)
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Check if provider profile exists
        if not hasattr(request.user, 'provider_profile'):
            return Response(
                {
                    'error': 'No provider profile found',
                    'message': 'Please complete provider onboarding first',
                    'onboarding_url': '/api/v1/auth/provider-onboarding/'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if already a provider
        if request.user.is_provider:
            return Response(
                {
                    'message': 'You are already an active provider',
                    'role': 'provider'
                },
                status=status.HTTP_200_OK
            )
        
        serializer = ActivateProviderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        
        return Response({
            'message': 'Provider role activated! You can now bid on jobs.',
            'role': 'provider',
            'can_bid_on_jobs': True,
            'profile_complete': request.user.provider_profile.is_complete()
        }, status=status.HTTP_200_OK)


class MyRolesView(APIView):
    """
    GET: Get current user's roles and available actions
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        response_data = {
            'user_id': user.id,
            'email': user.email,
            'name': user.get_full_name(),
            'roles': [],
            'available_actions': [],
            'onboarding_status': {},
            'message': None
        }
        
        # Check customer role
        if user.is_customer:
            response_data['roles'].append('customer')
            response_data['available_actions'].extend([
                'post_jobs',
                'view_jobs',
                'hire_providers',
                'leave_reviews'
            ])
        
        # Check provider role
        if user.is_provider:
            response_data['roles'].append('provider')
            response_data['available_actions'].extend([
                'bid_on_jobs',
                'view_available_jobs',
                'manage_bids',
                'view_provider_dashboard'
            ])
        
        # Provider onboarding status
        if hasattr(user, 'provider_profile'):
            profile = user.provider_profile
            response_data['onboarding_status']['provider_profile_exists'] = True
            response_data['onboarding_status']['provider_role_active'] = user.is_provider
            response_data['onboarding_status']['profile_complete'] = profile.is_complete()
            response_data['onboarding_status']['is_approved'] = profile.is_approved
            response_data['onboarding_status']['is_verified'] = profile.is_verified
            
            if not user.is_provider:
                response_data['onboarding_status']['action_needed'] = 'Activate provider role'
                response_data['onboarding_status']['activation_url'] = '/api/v1/auth/activate-provider/'
        else:
            response_data['onboarding_status']['provider_profile_exists'] = False
            response_data['onboarding_status']['can_onboard'] = True
            response_data['onboarding_status']['onboarding_url'] = '/api/v1/auth/provider-onboarding/'
        
        # Customer profile check
        if hasattr(user, 'customer_profile'):
            response_data['onboarding_status']['customer_profile_exists'] = True
            response_data['onboarding_status']['customer_role_active'] = user.is_customer
        
        # If no roles at all
        if not response_data['roles']:
            response_data['message'] = (
                "You haven't chosen a role yet. "
                "You can become a customer to post jobs, "
                "or become a provider to offer services."
            )
            response_data['available_actions'] = [
                {'action': 'become_customer', 'url': '/api/v1/auth/become-customer/'},
                {'action': 'become_provider', 'url': '/api/v1/auth/provider-onboarding/'}
            ]
        
        return Response(response_data)


class MyProfileView(APIView):
    """
    GET: Get user's complete profile including roles
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        # Basic user data
        user_data = CustomUserSerializer(user).data
        
        # Add profile data if they exist
        if hasattr(user, 'provider_profile'):
            user_data['provider_profile'] = ProviderProfileSerializer(user.provider_profile).data
        
        if hasattr(user, 'customer_profile'):
            user_data['customer_profile'] = CustomerProfileSerializer(user.customer_profile).data
        
        return Response(user_data)