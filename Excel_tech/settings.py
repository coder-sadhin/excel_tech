import os


from .local_settings import (
    SECRET_KEY, DEBUG, ALLOWED_HOSTS, DB_CONFIG, STEADFAST_API, MAINTENANCE, MAINTENANCE_END,
    TEMPLATES_DIR, STATICFILES_DIR, STATIC_DIR, MEDIA_DIR, LOGS_DIR, EMAIL_USER, EMAIL_PASSWORD, DEFAULT_EMAIL, 
    SITE_DOMAIN, SITE_URL, Client_ID, Clinet_SECRET
)
from Excel_tech.logging import LOGGING

# Build paths inside the project like this: os.path.join(BASE_DIR, 'subdir')
SETTINGS_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SETTINGS_DIR)
TEMPLATES_DIR = os.getenv('TEMPLATES_DIR', TEMPLATES_DIR)
STATICFILES_DIR = os.getenv('STATICFILES_DIR', STATICFILES_DIR)
STEADFAST_API = os.getenv('STEADFAST_API', STEADFAST_API)
STATIC_DIR = os.getenv('STATIC_DIR', STATIC_DIR)
MEDIA_DIR = os.getenv('MEDIA_DIR', MEDIA_DIR)
LOGS_DIR = os.getenv('LOGS_DIR', LOGS_DIR)


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = SECRET_KEY

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = DEBUG

ALLOWED_HOSTS = ALLOWED_HOSTS
if DEBUG:
    ACCOUNT_DEFAULT_HTTP_PROTOCOL = 'http'
else:
    ACCOUNT_DEFAULT_HTTP_PROTOCOL = 'https'

handler404 = 'Core.views.custom_404_view'

# Application definition
INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_extensions',
    'django.contrib.sites',
    # Allauth apps
    'simple_history',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    # Optional social providers
    'allauth.socialaccount.providers.google',
    
    'Core',
    'accounts',
    'products',
    'Accessories',
    'Cart',
    'Order',
    'Wallet',
    'UserDashBoard',
    'Revenue',
    'Outlets',
    'Banner',
    'Blogs',
]

AUTH_USER_MODEL = 'accounts.CustomUser'


JAZZMIN_SETTINGS = {
    "site_title": "Excel_Tech Admin",
    "site_header": "Excel Tech",
    "site_brand": "Excel Tech",
    "welcome_sign": "Welcome back! Check new orders below.",

    # Show UI builder (top right) to tweak colors live
    "show_ui_builder": True,

    # Customize dashboard icons and order
    "icons": {
        "orders.Order": "fas fa-shopping-cart",
    },
    "order_with_respect_to": ["Orders"],  # put your orders app first
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'allauth.account.middleware.AccountMiddleware',
    'Excel_tech.middleware.MaintenanceModeMiddleware',  # Custom maintenance mode middleware
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# mantainance mode settings
MAINTENANCE_MODE = MAINTENANCE  # Set to True to enable maintenance mode, False to disable
MAINTENANCE_END_TIME = MAINTENANCE_END

ROOT_URLCONF = 'Excel_tech.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'Core.context_processors.cart_count',
            ],
        },
    },
]

WSGI_APPLICATION = 'Excel_tech.wsgi.application'

# Database
DATABASES = {
    'default': DB_CONFIG
}


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = STATIC_DIR  # production, don't forget to run collectstatic
STATICFILES_DIRS = [STATICFILES_DIR]  # development environment

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = MEDIA_DIR

AUTHENTICATION_BACKENDS = [
    # 1. Allauth handles the Google/Social logic
    'allauth.account.auth_backends.AuthenticationBackend',
    
    # 2. YOUR custom backend handles the manual email/password logic
    'accounts.backends.EmailBackend', 
    
    # 3. Default Django backend
    'django.contrib.auth.backends.ModelBackend',
]

AUTH_USER_MODEL = 'accounts.CustomUser'
# Authentication settings
LOGIN_REDIRECT_URL = 'home'  # Replace with your homepage URL name
LOGOUT_REDIRECT_URL = 'home'


# Email settings for Gmail
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # Gmail's SMTP server
EMAIL_PORT = 587  # Port for TLS
EMAIL_USE_TLS = True  # Use TLS encryption
EMAIL_HOST_USER = EMAIL_USER  # Your Gmail address
EMAIL_HOST_PASSWORD = EMAIL_PASSWORD  # Your Gmail password or App Password  
DEFAULT_FROM_EMAIL = DEFAULT_EMAIL  # Default sender email

# Admin emails for notifications
ADMINS = [
    ('Admin Name', 'theexceltechbd@gmail.com'),
    # Add more admin emails as needed
]

SITE_URL = SITE_URL
SITE_ID = 1
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SITE_DOMAIN = SITE_DOMAIN
SITE_NAME = 'Excel Tech'


# NEW: Login methods (replaces ACCOUNT_AUTHENTICATION_METHOD)
ACCOUNT_LOGIN_METHODS = {'email'}
# NEW: Signup fields (replaces ACCOUNT_EMAIL_REQUIRED and ACCOUNT_USERNAME_REQUIRED)
ACCOUNT_SIGNUP_FIELDS = ['email*', 'password1*', 'password2*']
# NEW: Rate limiting (replaces ACCOUNT_LOGIN_ATTEMPTS_LIMIT/TIMEOUT)
ACCOUNT_RATE_LIMITS = {
    'login_failed': '5/d',  # 5 failed attempts per day
}

# This tells Allauth to automatically link the Google account 
SOCIALACCOUNT_ADAPTER = 'accounts.adapters.MySocialAccountAdapter'
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True

# Ensure email is verified or at least required
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_USER_MODEL_USERNAME_FIELD = None # If your CustomUser has no username
SOCIALACCOUNT_QUERY_EMAIL = True
SOCIALACCOUNT_EMAIL_REQUIRED = True
# Force Allauth to bypass the "Signup" page if the email already exists
SOCIALACCOUNT_AUTO_SIGNUP = True
ACCOUNT_EMAIL_VERIFICATION = "none"  # Disable email verification for social accounts (since we're auto-connecting)

# Ensure that the session cookie is renewed on every login
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True 

# This is the name of the cookie. If you change this, 
# it effectively "resets" the login state for all users.
SESSION_COOKIE_NAME = 'excel_tech_sessionid'

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True


# # Keep these existing settings (they're still valid)
# ACCOUNT_EMAIL_VERIFICATION = 'mandatory'
# ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
# ACCOUNT_LOGOUT_ON_GET = True
# ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 3

# # Redirect URLs
# LOGIN_REDIRECT_URL = '/'
# ACCOUNT_LOGOUT_REDIRECT_URL = '/'

# # Social account settings
# SOCIALACCOUNT_QUERY_EMAIL = True
# SOCIALACCOUNT_EMAIL_REQUIRED = True
# SOCIALACCOUNT_STORE_TOKENS = False
# # Auto-connect social accounts
# SOCIALACCOUNT_AUTO_SIGNUP = True



SOCIALACCOUNT_LOGIN_ON_GET = True  # Redirect to the login page after successful login
# Optional but useful settings
LOGIN_URL = 'login'
LOGOUT_URL = 'logout'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
ACCOUNT_LOGOUT_REDIRECT_URL = '/'  # Redirect to homepage after logout

# Provider specific settings 
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
        'OAUTH_PKCE_ENABLED': True,
        'REDIRECT_URI': 'https://exceltech.com.bd/custom-callback-url/',
    }
}

SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = Client_ID
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = Clinet_SECRET

CSRF_TRUSTED_ORIGINS = [
    'https://exceltech.com.bd',
    'https://www.exceltech.com.bd',
    'https://*.exceltech.com.bd',
    'http://localhost',
    'http://127.0.0.1',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]


IS_PRODUCTION = not DEBUG 
if IS_PRODUCTION:
    # Force all traffic to use HTTPS in production
    SECURE_SSL_REDIRECT = True

    # Ensure cookies are only sent over HTTPS in production
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True

    # Enable HTTP Strict Transport Security (HSTS) to force HTTPS connections for a year
    SECURE_HSTS_SECONDS = 31536000  # 1 year in seconds
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True  # Apply to all subdomains
    SECURE_HSTS_PRELOAD = True  # Optionally allow browsers to preload the HTTPS requirement

    # Enable the browser’s built-in XSS filter for added security
    SECURE_BROWSER_XSS_FILTER = True

    # Handle proxy headers when behind a reverse proxy (e.g., Nginx or Cloudflare)
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    USE_X_FORWARDED_HOST = True
else:
    # Disable SSL-related settings for local development
    SECURE_SSL_REDIRECT = False
    CSRF_COOKIE_SECURE = False
    SESSION_COOKIE_SECURE = False
    SECURE_BROWSER_XSS_FILTER = False 

# Logging Configuration
if os.getenv('DISABLE_LOGGING', False):  # for celery in jenkins ci only
    LOGGING_CONFIG = None
LOGGING = LOGGING

SESSION_ENGINE = 'django.contrib.sessions.backends.db'  # Use database session engine