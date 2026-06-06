# config/settings/base.py
from pathlib import Path
import os
from decouple import config # type: ignore

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Security - loaded from .env file
SECRET_KEY = config('SECRET_KEY', default='django-insecure-default-key-for-dev')
DEBUG = config('DEBUG', default=True, cast=bool)

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework.authtoken',
    'djoser',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    'drf_spectacular_sidecar',  # Added for Swagger UI static files
]

LOCAL_APPS = [
    'apps.users.apps.UsersConfig',
    'apps.marketplace.apps.MarketplaceConfig',
    'apps.jobs.apps.JobsConfig',
    'apps.bidding.apps.BiddingConfig',
    'apps.subscriptions.apps.SubscriptionsConfig',
    'apps.notifications.apps.NotificationsConfig',
    'apps.payments.apps.PaymentsConfig',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# Middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database - will be overridden in dev.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Use SQLite for now
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Lusaka'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom user model
AUTH_USER_MODEL = 'users.User'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# drf-spectacular (Swagger) settings
SPECTACULAR_SETTINGS = {
    'TITLE': 'Konaki Marketplace API',
    'DESCRIPTION': '''
    # Konaki Marketplace Platform API
    
    A complete marketplace connecting service providers with customers in Zambia.
    
    ## Authentication
    This API uses Token Authentication.
    
    ### Getting Started:
    1. **Register** a new user: `POST /api/v1/auth/users/`
    2. **Login** to get your token: `POST /api/v1/auth/token/login/`
    3. **Copy** the `auth_token` from the response
    4. **Add to headers**: `Authorization: Token your_token_here`
    
    ## User Roles
    - **Customer**: Can post jobs and hire providers
    - **Provider**: Can bid on jobs and offer services
    
    *Note: Users can be both customers AND providers!*
    
    ## Role Workflow
    1. Register as a generic user
    2. Become a customer (no form needed)
    3. Or become a provider (requires business details form)
    4. Activate provider role after profile creation
    
    ## Endpoint Categories
    - **Authentication**: Register, login, logout
    - **Role Management**: Become customer, provider onboarding, activate provider
    - **User Profile**: View and update profile
    - **Job Management**: Coming soon
    - **Bidding System**: Coming soon
    
    ## Error Codes
    - `200`: Success
    - `201`: Created
    - `400`: Bad Request (invalid data)
    - `401`: Unauthorized (missing or invalid token)
    - `403`: Forbidden (insufficient permissions)
    - `404`: Not Found
    - `500`: Server Error
    ''',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,
        'displayOperationId': True,
        'displayRequestDuration': True,
        'filter': True,
    },
    # Use sidecar to serve Swagger UI static files locally
    'SWAGGER_UI_DIST': 'SIDECAR',
    'SWAGGER_UI_FAVICON_HREF': 'SIDECAR',
    'REDOC_DIST': 'SIDECAR',
    'TAGS': [
        {'name': 'Authentication', 'description': 'User registration, login, and logout endpoints'},
        {'name': 'Role Management', 'description': 'Customer and provider role activation'},
        {'name': 'User Profile', 'description': 'View and manage user profiles'},
        {'name': 'Marketplace', 'description': 'Categories and services (coming soon)'},
        {'name': 'Jobs', 'description': 'Job posting and management (coming soon)'},
        {'name': 'Bidding', 'description': 'Bidding system for providers (coming soon)'},
    ],
}

# Djoser settings
DJOSER = {
    'USER_ID_FIELD': 'id',
    'LOGIN_FIELD': 'email',
    'USER_CREATE_PASSWORD_RETYPE': True,
    'SET_PASSWORD_RETYPE': True,
    'SEND_ACTIVATION_EMAIL': False,
    'SERIALIZERS': {
        'user_create': 'apps.users.serializers.CustomUserCreateSerializer',
        'user': 'apps.users.serializers.CustomUserSerializer',
        'current_user': 'apps.users.serializers.CustomUserSerializer',
    },
}

# CORS settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
]
CORS_ALLOW_CREDENTIALS = True