"""
Django settings for Telugu Web Media News Portal.
"""

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-telugu-web-media-change-this-in-production-2024!'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['*']


# ============================================================
# APPLICATION DEFINITION
# ============================================================
INSTALLED_APPS = [
    # Django default apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'django.contrib.sitemaps',

    # Third-party apps
    'django_ckeditor_5',
    'django_cleanup.apps.CleanupConfig',
    'compressor',

    # Our custom apps
    'core.apps.CoreConfig',
    'accounts.apps.AccountsConfig',
    'news.apps.NewsConfig',
    'categories.apps.CategoriesConfig',
    'advertisements.apps.AdvertisementsConfig',
    'dashboard.apps.DashboardConfig',
    'gallery.apps.GalleryConfig',
    'pages.apps.PagesConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.gzip.GZipMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.CacheControlMiddleware',  # ✨ Add this
]

ROOT_URLCONF = 'telugu_news.urls'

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
                'core.context_processors.site_settings',
                'categories.context_processors.categories_processor',
                'advertisements.context_processors.advertisements_processor',
                'news.context_processors.breaking_news_processor',
            ],
        },
    },
]

WSGI_APPLICATION = 'telugu_news.wsgi.application'


# ============================================================
# DATABASE CONFIGURATION
# ============================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ============================================================
# PASSWORD VALIDATION
# ============================================================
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


# ============================================================
# INTERNATIONALIZATION
# ============================================================
LANGUAGE_CODE = 'en-us'  # Telugu language code
TIME_ZONE = 'Asia/Kolkata'  # Indian Standard Time
USE_I18N = True
USE_TZ = True


# ============================================================
# STATIC FILES CONFIGURATION
# ============================================================
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Static files finders
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
    'compressor.finders.CompressorFinder',
]

# Compress CSS/JS in production
COMPRESS_ENABLED = not DEBUG  # Only compress in production
COMPRESS_OFFLINE = not DEBUG
COMPRESS_CSS_HEURISTIC_PERIOD = 60 * 60 * 24 * 30  # 30 days

# Django 5.x requires both 'default' and 'staticfiles' configurations
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}


# ============================================================
# MEDIA FILES CONFIGURATION
# ============================================================
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ============================================================
# DEFAULT PRIMARY KEY FIELD TYPE
# ============================================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ============================================================
# AUTHENTICATION SETTINGS
# ============================================================
LOGIN_URL = '/admin/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/admin/'


# ============================================================
# EMAIL CONFIGURATION (for password reset)
# ============================================================
# For development - prints emails to console
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# For production - use SMTP (Gmail example)
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'your-email@gmail.com'
# EMAIL_HOST_PASSWORD = 'your-app-password'

DEFAULT_FROM_EMAIL = 'తెలుగు Web మీడియా <noreply@teluguwebmedia.com>'


# ============================================================
# CKEDITOR 5 CONFIGURATION
# ============================================================
CKEDITOR_5_CONFIGS = {
    'default': {
        'toolbar': [
            'heading', '|',
            'bold', 'italic', 'underline', 'strikethrough', '|',
            'fontSize', 'fontFamily', 'fontColor', 'fontBackgroundColor', '|',
            'alignment', '|',
            'bulletedList', 'numberedList', 'todoList', '|',
            'outdent', 'indent', '|',
            'blockQuote', 'insertTable', '|',
            'link', 'imageUpload', 'mediaEmbed', '|',
            'horizontalLine', 'specialCharacters', '|',
            'undo', 'redo', '|',
            'sourceEditing',
        ],
        'height': '400px',
        'width': '100%',
        'language': 'te',
        'image': {
            'toolbar': [
                'imageTextAlternative', '|',
                'imageStyle:alignLeft',
                'imageStyle:alignRight',
                'imageStyle:alignCenter',
                'imageStyle:side', '|',
            ],
        },
        'table': {
            'contentToolbar': [
                'tableColumn', 'tableRow', 'mergeTableCells',
                'tableProperties', 'tableCellProperties',
            ],
        },
    },
    'minimal': {
        'toolbar': [
            'bold', 'italic', 'underline', '|',
            'link', '|',
            'bulletedList', 'numberedList', '|',
            'undo', 'redo',
        ],
        'height': '200px',
        'width': '100%',
    },
}

CKEDITOR_5_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
CKEDITOR_5_UPLOAD_PATH = "ckeditor/"


# ============================================================
# DJANGO COMPRESSOR SETTINGS
# ============================================================
COMPRESS_ENABLED = True
COMPRESS_CSS_HEURISTIC_PERIOD = 60 * 60 * 24 * 30  # 30 days
COMPRESS_CSS_FILTERS = [
    'compressor.filters.css_default.CssAbsoluteFilter',
    'compressor.filters.cssmin.rCSSMinFilter',
]
COMPRESS_JS_FILTERS = [
    'compressor.filters.jsmin.rJSMinFilter',
]


# ============================================================
# SITE CONFIGURATION (Custom settings for our news portal)
# ============================================================
SITE_NAME = 'తెలుగు Web మీడియా'
SITE_TAGLINE = 'మన ఊరు • మన వార్త'
SITE_DESCRIPTION = 'తెలుగు వెబ్ మీడియా - తాజా తెలుగు వార్తలు, రాజకీయాలు, క్రీడలు, సినిమా, ఆరోగ్యం మరియు మరిన్ని.'
SITE_KEYWORDS = 'తెలుగు వార్తలు, Telugu News, AP News, Telangana News, Telugu Web Media'
SITE_EMAIL = 'info@teluguwebmedia.com'
SITE_PHONE = '+91 9876543210'
SITE_ADDRESS = 'Hyderabad, Telangana, India'


# ============================================================
# PAGINATION SETTINGS
# ============================================================
ARTICLES_PER_PAGE = 12
DASHBOARD_ARTICLES_PER_PAGE = 20


# ============================================================
# IMAGE SETTINGS
# ============================================================
MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # 5MB
THUMBNAIL_SIZE = (400, 300)
FEATURED_IMAGE_SIZE = (1200, 675)  # 16:9 ratio


# ============================================================
# SESSION SETTINGS
# ============================================================
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7  # 1 week
SESSION_SAVE_EVERY_REQUEST = True


# ============================================================
# LOGGING CONFIGURATION
# ============================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'error.log',
            'formatter': 'verbose',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}

# ============================================================
# CACHING CONFIGURATION
# ============================================================
# File-based caching for development
# In production, use Redis or Memcached
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
        'LOCATION': BASE_DIR / 'cache',
        'TIMEOUT': 300,  # 5 minutes default
        'OPTIONS': {
            'MAX_ENTRIES': 1000,
            'CULL_FREQUENCY': 3,
        }
    }
}

# Cache key prefix to avoid conflicts
CACHE_MIDDLEWARE_KEY_PREFIX = 'twm'
CACHE_MIDDLEWARE_SECONDS = 300  # 5 minutes

# Session caching (faster than DB)
SESSION_ENGINE = 'django.contrib.sessions.backends.cached_db'

# ============================================================
# SECURITY HEADERS
# ============================================================
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'SAMEORIGIN'

# ============================================================
# PERFORMANCE SETTINGS
# ============================================================
# Limit upload size to 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# Database connection pooling
DATABASES['default']['CONN_MAX_AGE'] = 60  # 60 seconds