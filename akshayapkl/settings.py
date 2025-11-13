import os
from pathlib import Path
from django.contrib.messages import constants as messages

# -------------------------------
# BASE DIR
# -------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# -------------------------------
# SECURITY
# -------------------------------
SECRET_KEY = 'your-secret-key'  # Change this in production
DEBUG = True

ALLOWED_HOSTS = [
    '127.0.0.1',
    'localhost',
    '192.168.1.200',  # your LAN IP (no spaces!)
]

CSRF_TRUSTED_ORIGINS = [
    'http://192.168.1.200:8000',
    'https://dormered-unforgeable-phyliss.ngrok-free.dev'
]

# -------------------------------
# APPLICATIONS
# -------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',

    # Local apps
    'staff',
]

# -------------------------------
# MIDDLEWARE
# -------------------------------
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# -------------------------------
# URL CONFIG
# -------------------------------
ROOT_URLCONF = 'akshayapkl.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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

WSGI_APPLICATION = 'akshayapkl.wsgi.application'

# -------------------------------
# DATABASE
# -------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': 'akshayapkl',
        'USER': 'postgres',
        'PASSWORD': 'Pulikkal@123',
        'HOST': 'localhost',  
        'PORT': '5432',
    }
}

# -------------------------------
# STATIC & MEDIA FILES
# -------------------------------
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'static_root'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# -------------------------------
# DEFAULT PK FIELD
# -------------------------------
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# -------------------------------
# AUTH REDIRECTS
# -------------------------------
LOGIN_URL = '/staff/login/'
LOGIN_REDIRECT_URL = '/staff/'
LOGOUT_REDIRECT_URL = '/staff/login/'

# -------------------------------
# DJANGO MESSAGES
# -------------------------------
MESSAGE_TAGS = {
    messages.DEBUG: 'debug',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}

# -------------------------------
# EMAIL SETTINGS (SMTP)
# -------------------------------
EMAIL_USE_TLS = True
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_HOST_USER = 'sabithc040@gmail.com'
EMAIL_HOST_PASSWORD = 'gcjk oaso zepl zxnd'
DEFAULT_FROM_EMAIL = 'Staff Management System <no-reply@staffsystem.com>'
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# PASSWORD RESET SETTINGS
PASSWORD_RESET_TIMEOUT = 1800  # 30 minutes

# -------------------------------
# CUSTOM SETTINGS
# -------------------------------
MANAGER_SIGNUP_CODE = 'SECRET123'
