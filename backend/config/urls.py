# config/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from apps.users.views import (
    BecomeCustomerView,
    ProviderOnboardingView,
    ActivateProviderView,
    MyRolesView,
    MyProfileView
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # OpenAPI schema (JSON format)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    
    # Swagger UI
    path('swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    
    # ReDoc
    path('redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # Djoser authentication endpoints
    path('api/v1/auth/', include('djoser.urls')),
    path('api/v1/auth/', include('djoser.urls.authtoken')),
    
    # Custom role management endpoints
    path('api/v1/auth/become-customer/', BecomeCustomerView.as_view(), name='become-customer'),
    path('api/v1/auth/provider-onboarding/', ProviderOnboardingView.as_view(), name='provider-onboarding'),
    path('api/v1/auth/activate-provider/', ActivateProviderView.as_view(), name='activate-provider'),
    path('api/v1/auth/my-roles/', MyRolesView.as_view(), name='my-roles'),
    path('api/v1/auth/my-profile/', MyProfileView.as_view(), name='my-profile'),
    
    
    path('api/v1/marketplace/', include('apps.marketplace.urls')), # <--- NEW
  
    path('api/v1/jobs/', include('apps.jobs.urls')),
    path('api/v1/bidding/', include('apps.bidding.urls')),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)