# apps/users/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from djoser.serializers import UserCreateSerializer, UserSerializer
from .models import ProviderProfile, CustomerProfile

User = get_user_model()


class CustomUserCreateSerializer(UserCreateSerializer):
    class Meta(UserCreateSerializer.Meta):
        model = User
        fields = (
            'id', 'email', 'username', 'password', 
            'first_name', 'last_name', 'phone_number', 
            'address', 'city'
        )
    
    def create(self, validated_data):
        user = super().create(validated_data)
        return user


class BecomeCustomerSerializer(serializers.Serializer):
    def save(self, user):
        user.become_customer()
        return user


class ProviderOnboardingSerializer(serializers.Serializer):
    business_name = serializers.CharField(max_length=200)
    category_id = serializers.IntegerField()
    years_of_experience = serializers.IntegerField(min_value=0, max_value=50)
    business_registration_number = serializers.CharField(required=False, allow_blank=True)
    bio = serializers.CharField(required=False, allow_blank=True)
    
    def save(self, user):
        if hasattr(user, 'provider_profile'):
            raise serializers.ValidationError("Provider profile already exists")
        
        provider_profile = ProviderProfile.objects.create(
            user=user,
            business_name=self.validated_data['business_name'],
            category_id=self.validated_data['category_id'],
            years_of_experience=self.validated_data.get('years_of_experience', 0),
            business_registration_number=self.validated_data.get('business_registration_number', ''),
            bio=self.validated_data.get('bio', '')
        )
        
        user.has_completed_provider_onboarding = True
        user.save()
        
        return provider_profile


class ActivateProviderSerializer(serializers.Serializer):
    def save(self, user):
        if not hasattr(user, 'provider_profile'):
            raise serializers.ValidationError("Please complete provider onboarding first")
        user.become_provider()
        return user


class ProviderProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProviderProfile
        fields = '__all__'
        read_only_fields = ['is_verified', 'is_approved', 'rating_avg', 'total_reviews', 'completed_jobs']


class CustomerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerProfile
        fields = '__all__'
        read_only_fields = ['total_jobs_posted']


class CustomUserSerializer(UserSerializer):
    has_customer_role = serializers.BooleanField(source='is_customer', read_only=True)
    has_provider_role = serializers.BooleanField(source='is_provider', read_only=True)
    has_provider_profile = serializers.SerializerMethodField()
    
    class Meta(UserSerializer.Meta):
        model = User
        fields = (
            'id', 'email', 'username', 'first_name', 'last_name',
            'phone_number', 'address', 'city', 'country',
            'profile_picture', 'created_at',
            'has_customer_role', 'has_provider_role', 'has_provider_profile'
        )
    
    def get_has_provider_profile(self, obj):
        return hasattr(obj, 'provider_profile')