"""
Django settings for KALRO Automated Agro-weather Advisory System.
Single file configuration for all environments with environment variable overrides.
"""
import os
import sys
from pathlib import Path
from datetime import timedelta
from django.core.management.utils import get_random_secret_key

# ============================================================================
# 1. PATHS AND ENVIRONMENT
# ============================================================================

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / 'apps'))

# Environment detection
ENVIRONMENT = os.environ.get('DJANGO_ENVIRONMENT', 'development')
IS_PRODUCTION = ENVIRONMENT == 'production'
IS_STAGING = ENVIRONMENT == 'staging'
IS_TESTING = ENVIRONMENT == 'test'
IS_DEVELOPMENT = ENVIRONMENT == 'development'

# Application version
APP_VERSION = '1.0.0'

# ============================================================================
# 2. SECURITY SETTINGS
# ============================================================================

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', get_random_secret_key())

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.environ.get('DJANGO_DEBUG', 'False').lower() == 'true'

if IS_PRODUCTION:
    DEBUG = False
    ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')
    CSRF_TRUSTED_ORIGINS = os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',')
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
elif IS_STAGING:
    DEBUG = False
    ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'staging.kalro.go.ke').split(',')
    SECURE_SSL_REDIRECT = True
else:
    DEBUG = True
    ALLOWED_HOSTS = ['*']
    SECURE_SSL_REDIRECT = False

# ============================================================================
# 3. APPLICATION DEFINITION
# ============================================================================

DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # 'django.contrib.gis',
    'django.contrib.postgres',
]

THIRD_PARTY_APPS = [
    # REST Framework
    'rest_framework',
    'rest_framework.authtoken',
    # 'rest_framework_gis',
    'corsheaders',
    'django_filters',
    
    # Authentication
    'rest_framework_simplejwt',
    'dj_rest_auth',
    'dj_rest_auth.registration',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'django_otp',
    'django_otp.plugins.otp_totp',
    'django_otp.plugins.otp_static',
    'two_factor',
    
    # API Documentation
    'drf_spectacular',
    'drf_spectacular_sidecar',
    
    # Async Tasks
    'django_celery_beat',
    'django_celery_results',
    
    # GIS and Maps
    # 'leaflet',
    'djgeojson',
    
    # File Management
    'storages',
    'django_cleanup.apps.CleanupConfig',
    
    # Admin Enhancements
    'admin_interface',
    'colorfield',
    'import_export',
    'rangefilter',
    
    # 'health_check',                             # required
    # 'health_check.db',                          # database backend
    # 'health_check.cache',                       # cache backend
    # 'health_check.storage',                     # storage backend
    # 'health_check.contrib.migrations',          # migrations health check

    'django_prometheus',
    
    # Security
    'axes',
    'defender',
    'csp',
    
    # Utilities
    'django_extensions',
    'crispy_forms',
    'crispy_bootstrap5',
    'widget_tweaks',
    'phonenumber_field',
    'django_countries',
    'timezone_field',
    'auditlog',
    'simple_history',
    'safedelete',
    'django_htmx',
    
    # Channels (WebSocket)
    'channels',

    # GraphQL
    'graphene_django',
    
    # Feature Flags
    'waffle',
]

LOCAL_APPS = [
    'core',
    'locations',
    'agriculture',
    'beneficiaries',
    'staff',
    'agents',
    'advisories',
    'communications',
    'analytics',
    'reports',
    'translations',
    'ussd',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ============================================================================
# 4. MIDDLEWARE
# ============================================================================

MIDDLEWARE = [
    'django_prometheus.middleware.PrometheusBeforeMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    "allauth.account.middleware.AccountMiddleware",
    'django_otp.middleware.OTPMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'csp.middleware.CSPMiddleware',
    'axes.middleware.AxesMiddleware',
    'simple_history.middleware.HistoryRequestMiddleware',
    'auditlog.middleware.AuditlogMiddleware',
    'waffle.middleware.WaffleMiddleware',
    'django_htmx.middleware.HtmxMiddleware',
    'core.middleware.DataProtectionAuditMiddleware',
    'core.middleware.RequestLoggingMiddleware',
    'django_prometheus.middleware.PrometheusAfterMiddleware',
]

# ============================================================================
# 5. TEMPLATES
# ============================================================================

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
                'django.template.context_processors.i18n',
                'django.template.context_processors.media',
                'django.template.context_processors.static',
                'django.template.context_processors.tz',
            ],
        },
    },
]

# ============================================================================
# 6. DATABASE CONFIGURATION
# ============================================================================

if IS_PRODUCTION or IS_STAGING:
    DATABASES = {
        'default': {
            # 'ENGINE': 'django.contrib.gis.db.backends.postgis',
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME', 'kalro_advisory_db3'),
            'USER': os.environ.get('DB_USER', 'postgres'),
            'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '5432'),
            'CONN_MAX_AGE': 600,
            'OPTIONS': {
                'connect_timeout': 10,
                'application_name': f'kalro_{ENVIRONMENT}',
                'sslmode': 'require',
            },
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME', 'kalro_advisory_db3'),
            'USER': os.environ.get('DB_USER', 'postgres'),
            'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '5432'),
            'CONN_MAX_AGE': 60,
        }
    }

if IS_TESTING:
    DATABASES['default'] = {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'kalro_advisory_db3'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }

# ============================================================================
# 7. CACHE CONFIGURATION
# ============================================================================

REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379')

# CACHES = {
#     'default': {
#         'BACKEND': 'django_prometheus.cache.backends.redis.RedisCache',
#         'LOCATION': f'{REDIS_URL}/0',
#         'OPTIONS': {
#             'CLIENT_CLASS': 'django_redis.client.DefaultClient',
#             'PARSER_CLASS': 'redis.connection.HiredisParser',
#             'CONNECTION_POOL_CLASS': 'redis.BlockingConnectionPool',
#             'CONNECTION_POOL_CLASS_KWARGS': {
#                 'max_connections': 50,
#                 'timeout': 20,
#             },
#         },
#         'KEY_PREFIX': 'kalro',
#     },
#     'sessions': {
#         'BACKEND': 'django_prometheus.cache.backends.redis.RedisCache',
#         'LOCATION': f'{REDIS_URL}/1',
#         'OPTIONS': {
#             'CLIENT_CLASS': 'django_redis.client.DefaultClient',
#         },
#         'KEY_PREFIX': 'kalro_sessions',
#     },
    
# }


CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'kalro-default',
    },
    'sessions': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'kalro-sessions',
    },
    'weather': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'weather-cache',
    },
}
# ============================================================================
# 8. SESSION AND CSRF
# ============================================================================

# SESSION_ENGINE = 'django.contrib.sessions.backends.cached_db'
SESSION_ENGINE = 'django.contrib.sessions.backends.db'

# SESSION_CACHE_ALIAS = 'sessions'
SESSION_COOKIE_AGE = 28800  # 8 hours
SESSION_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

CSRF_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Lax'

# ============================================================================
# 9. AUTHENTICATION AND PASSWORD VALIDATION
# ============================================================================

# AUTH_PASSWORD_VALIDATORS = [
#     {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
#     {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 12}},
#     {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
#     {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
#     {'NAME': 'core.validators.ComplexPasswordValidator'},
# ]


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




AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

AUTH_USER_MODEL = 'staff.Staff'

LOGIN_URL = 'two_factor:login'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# Axes configuration (login protection)
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=30)
AXES_LOCKOUT_CALLABLE = 'core.utils.is_locked_out'
AXES_RESET_ON_SUCCESS = True
AXES_ENABLE_ACCESS_FAILURE_LOG = True
AXES_LOCK_OUT_AT_FAILURE = True

# Two-factor authentication
TWO_FACTOR_PATCH_ADMIN = False

TWO_FACTOR_LOGIN_TIMEOUT = 604800  # 1 week
TWO_FACTOR_REMEMBER_COOKIE_AGE = 2592000  # 30 days

# ============================================================================
# 10. INTERNATIONALIZATION
# ============================================================================

LANGUAGE_CODE = 'sw'
TIME_ZONE = 'Africa/Nairobi'
USE_I18N = True
USE_L10N = True
USE_TZ = True

LANGUAGES = [
    ('en', 'English'),
    ('sw', 'Kiswahili'),
    ('dho', 'Dholuo'),
    ('kam', 'Kikamba'),
    ('kik', 'Kikuyu'),
    ('kal', 'Kalenjin'),
    ('luy', 'Luhya'),
    ('mer', 'Kimeru'),
    ('maa', 'Maasai'),
    ('som', 'Somali'),
]

LOCALE_PATHS = [BASE_DIR / 'locale']

# ============================================================================
# 11. STATIC AND MEDIA FILES
# ============================================================================

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
]

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

FILE_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10MB

# ============================================================================
# 12. STORAGE CONFIGURATION (Cloud for Production)
# ============================================================================

if IS_PRODUCTION or IS_STAGING:
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = os.environ.get('AWS_STORAGE_BUCKET_NAME')
    AWS_S3_REGION_NAME = os.environ.get('AWS_S3_REGION_NAME', 'eu-west-1')
    AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
    AWS_DEFAULT_ACL = 'private'
    AWS_S3_OBJECT_PARAMETERS = {
        'CacheControl': 'max-age=86400',
        'ServerSideEncryption': 'AES256',
    }
    AWS_S3_FILE_OVERWRITE = False
    AWS_QUERYSTRING_AUTH = True
    AWS_QUERYSTRING_EXPIRE = 3600
    
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    MEDIA_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/media/'

# ============================================================================
# 13. DJANGO REST FRAMEWORK
# ============================================================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ] + (['rest_framework.renderers.BrowsableAPIRenderer'] if DEBUG else []),
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'core.pagination.StandardResultsSetPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
        'rest_framework.throttling.ScopedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '20/minute',
        'user': '1000/day',
        'ussd': '100/minute',
        'sms': '50/minute',
        'advisory_generate': '5/minute',
    },
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'EXCEPTION_HANDLER': 'core.exceptions.custom_exception_handler',
    'DATETIME_FORMAT': '%Y-%m-%dT%H:%M:%S%z',
    'COERCE_DECIMAL_TO_STRING': False,
    'NUM_PROXIES': 1 if IS_PRODUCTION else 0,
}

# ============================================================================
# 14. JWT SETTINGS
# ============================================================================

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'ISSUER': 'KALRO',
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

# ============================================================================
# 15. API DOCUMENTATION (DRF Spectacular)
# ============================================================================

SPECTACULAR_SETTINGS = {
    'TITLE': 'KALRO Agro-Weather Advisory API',
    'DESCRIPTION': 'API for KALRO Automated Agro-Weather Advisory System',
    'VERSION': APP_VERSION,
    'SERVE_INCLUDE_SCHEMA': False,
    'SWAGGER_UI_DIST': 'SIDECAR',
    'SWAGGER_UI_FAVICON_HREF': 'SIDECAR',
    'REDOC_DIST': 'SIDECAR',
    'CONTACT': {
        'name': 'KALRO ICT Support',
        'email': 'ict@kalro.go.ke',
        'url': 'https://www.kalro.org',
    },
    'LICENSE': {'name': 'Proprietary'},
    'TAGS': [
        {'name': 'locations', 'description': 'Location management (Counties, Wards)'},
        {'name': 'farmers', 'description': 'Farmer registration and management'},
        {'name': 'advisories', 'description': 'Agricultural advisories'},
        {'name': 'communications', 'description': 'SMS, USSD, WhatsApp communications'},
        {'name': 'analytics', 'description': 'Analytics and effectiveness tracking'},
        {'name': 'reports', 'description': 'Reporting and dashboards'},
    ],
    'COMPONENT_SPLIT_REQUEST': True,
    'ENABLE_DJANGO_DEPLOY_CHECK': not DEBUG,
}

# ============================================================================
# 16. CORS CONFIGURATION
# ============================================================================

if IS_PRODUCTION:
    CORS_ALLOWED_ORIGINS = os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',')
else:
    CORS_ALLOW_ALL_ORIGINS = DEBUG

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_METHODS = ['DELETE', 'GET', 'OPTIONS', 'PATCH', 'POST', 'PUT']
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# ============================================================================
# 17. CSP (Content Security Policy)
# ============================================================================

if IS_PRODUCTION:
    CSP_DEFAULT_SRC = ("'self'",)
    CSP_SCRIPT_SRC = ("'self'", "'unsafe-inline'", 'https://cdn.jsdelivr.net', 'https://unpkg.com')
    CSP_STYLE_SRC = ("'self'", "'unsafe-inline'", 'https://cdn.jsdelivr.net', 'https://fonts.googleapis.com')
    CSP_FONT_SRC = ("'self'", 'https://fonts.gstatic.com')
    CSP_IMG_SRC = ("'self'", 'data:', 'https:', 'blob:')
    CSP_MEDIA_SRC = ("'self'", 'blob:')
    CSP_FRAME_SRC = ("'self'",)
    CSP_CONNECT_SRC = ("'self'",) if not DEBUG else ("'self'", 'ws:', 'wss:')
    CSP_REPORT_URI = ('/csp-report/',)

# ============================================================================
# 18. CELERY CONFIGURATION
# ============================================================================

# CELERY_BROKER_URL = f'{REDIS_URL}/2'
CELERY_BROKER_URL = None  # Disable broker


CELERY_RESULT_BACKEND = 'django-db'

CELERY_CACHE_BACKEND = 'django-cache'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_ENABLE_UTC = True
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_WORKER_MAX_TASKS_PER_CHILD = 1000
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# Celery Beat Schedule
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {   
    'generate-daily-advisories': {
        'task': 'apps.advisories.tasks.generate_daily_advisories',
        'schedule': crontab(hour=6, minute=0),
    },
    'cleanup-old-sessions': {
        'task': 'core.tasks.cleanup_old_sessions',
        'schedule': crontab(hour=2, minute=0),
    },
    'send-pending-sms': {
        'task': 'apps.communications.tasks.send_pending_sms',
        'schedule': timedelta(minutes=5),
    },
    'generate-daily-reports': {
        'task': 'apps.reports.tasks.generate_daily_reports',
        'schedule': crontab(hour=1, minute=0),
    },
    'check-pest-alerts': {
        'task': 'apps.advisories.tasks.check_pest_alerts',
        'schedule': crontab(hour='*/6', minute=30),
    },
    'update-farmer-engagement-scores': {
        'task': 'apps.analytics.tasks.update_engagement_scores',
        'schedule': crontab(hour=3, minute=0, day_of_week=1),  # Weekly on Monday
    },
    'cleanup-old-logs': {
        'task': 'core.tasks.cleanup_old_logs',
        'schedule': crontab(hour=0, minute=0, day_of_month=1),  # Monthly
    },
}

# ============================================================================
# 19. CHANNELS (WEBSOCKET) CONFIGURATION
# ============================================================================

ASGI_APPLICATION = 'config.asgi.application'

# CHANNEL_LAYERS = {
#     'default': {
#         'BACKEND': 'channels_redis.core.RedisChannelLayer',
#         'CONFIG': {
#             'hosts': [f'{REDIS_URL}/3'],
#             'symmetric_encryption_keys': [SECRET_KEY],
#         },
#     },
# }



CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}


# ============================================================================
# 20. GRAPHENE (GRAPHQL) CONFIGURATION
# ============================================================================

GRAPHENE = {
    'SCHEMA': 'config.schema.schema',
    'MIDDLEWARE': [
        'graphql_jwt.middleware.JSONWebTokenMiddleware',
        'graphene_django.debug.DjangoDebugMiddleware',
    ],
}

# ============================================================================
# 21. LOGGING CONFIGURATION
# ============================================================================

# ============================================================================
# 21. LOGGING CONFIGURATION (SIMPLIFIED - NO CUSTOM FILTERS)
# ============================================================================

LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'simple': {
            'format': '[{levelname}] {asctime} {message}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'dpa_audit': {
            'format': '[DPA_AUDIT] {asctime} | {message}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'json': {
            'format': '{"level": "%(levelname)s", "timestamp": "%(asctime)s", "module": "%(module)s", "message": "%(message)s"}',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
    },
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG' if DEBUG else 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
            'filters': ['require_debug_true'] if DEBUG else [],
        },
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': str(LOGS_DIR / 'kalro.log'),
            'maxBytes': 10485760,  # 10MB
            'backupCount': 30,
            'formatter': 'verbose',
        },
        'dpa_audit_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': str(LOGS_DIR / 'dpa_audit.log'),
            'maxBytes': 10485760,  # 10MB
            'backupCount': 90,  # 90 days retention
            'formatter': 'dpa_audit',
        },
        'error_file': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': str(LOGS_DIR / 'error.log'),
            'maxBytes': 10485760,  # 10MB
            'backupCount': 30,
            'formatter': 'verbose',
        },
        'mail_admins': {
            'level': 'ERROR',
            'class': 'django.utils.log.AdminEmailHandler',
            'filters': ['require_debug_false'],
        },
        'json_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': str(LOGS_DIR / 'kalro.json'),
            'maxBytes': 10485760,  # 10MB
            'backupCount': 30,
            'formatter': 'json',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.request': {
            'handlers': ['error_file', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.security': {
            'handlers': ['error_file', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.db.backends': {
            'handlers': ['console'] if DEBUG else [],
            'level': 'DEBUG' if DEBUG else 'ERROR',
            'propagate': False,
        },
        'dpa_audit': {
            'handlers': ['dpa_audit_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console', 'file', 'error_file'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': True,
        },
        'celery': {
            'handlers': ['console', 'file', 'error_file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}

# JSON logging for production
if IS_PRODUCTION:
    LOGGING['handlers']['file']['formatter'] = 'json'
    LOGGING['loggers']['django']['handlers'] = ['json_file', 'mail_admins']
    LOGGING['loggers']['apps']['handlers'] = ['json_file', 'error_file']
    # Disable console logging in production
    LOGGING['loggers']['django']['handlers'] = ['json_file']
    LOGGING['root']['handlers'] = ['json_file']

# ============================================================================
# 22. THIRD-PARTY INTEGRATIONS
# ============================================================================

# Africa's Talking
AFRICASTALKING_USERNAME = os.environ.get('AFRICASTALKING_USERNAME', '')
AFRICASTALKING_API_KEY = os.environ.get('AFRICASTALKING_API_KEY', '')
AFRICASTALKING_SENDER_ID = os.environ.get('AFRICASTALKING_SENDER_ID', 'KALRO')

# Twilio
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')
TWILIO_WHATSAPP_NUMBER = os.environ.get('TWILIO_WHATSAPP_NUMBER', '')

# Google Translate API
GOOGLE_TRANSLATE_API_KEY = os.environ.get('GOOGLE_TRANSLATE_API_KEY', '')

# M-Pesa API
MPESA_CONSUMER_KEY = os.environ.get('MPESA_CONSUMER_KEY', '')
MPESA_CONSUMER_SECRET = os.environ.get('MPESA_CONSUMER_SECRET', '')
MPESA_PASSKEY = os.environ.get('MPESA_PASSKEY', '')
MPESA_SHORTCODE = os.environ.get('MPESA_SHORTCODE', '')
MPESA_ENVIRONMENT = 'production' if IS_PRODUCTION else 'sandbox'

# Sentry
if IS_PRODUCTION and os.environ.get('SENTRY_DSN'):
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration
    from sentry_sdk.integrations.celery import CeleryIntegration
    from sentry_sdk.integrations.redis import RedisIntegration
    
    sentry_sdk.init(
        dsn=os.environ.get('SENTRY_DSN'),
        integrations=[DjangoIntegration(), CeleryIntegration(), RedisIntegration()],
        traces_sample_rate=0.1,
        send_default_pii=False,
        environment=ENVIRONMENT,
        release=APP_VERSION,
    )

# ============================================================================
# 23. APPLICATION-SPECIFIC SETTINGS
# ============================================================================

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Crispy Forms
CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

# Admin Interface
ADMIN_INTERFACE_THEME = 'kalro'

# Leaflet (Maps)
LEAFLET_CONFIG = {
    'DEFAULT_CENTER': (0.0236, 37.9062),  # Kenya center
    'DEFAULT_ZOOM': 6,
    'MIN_ZOOM': 5,
    'MAX_ZOOM': 18,
    'TILES': 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    'ATTRIBUTION_PREFIX': 'KALRO Agro-Weather Advisory',
}

# Phone number field
PHONENUMBER_DEFAULT_REGION = 'KE'
PHONENUMBER_DB_FORMAT = 'INTERNATIONAL'

# Audit log
# AUDITLOG_INCLUDE_ALL_MODELS = False

AUDITLOG_INCLUDE_ALL_MODELS = True
AUDITLOG_EXCLUDE_TRACKING_MODELS = ('sessions', 'migrations', 'django_admin_log')

# Django Import Export
IMPORT_EXPORT_USE_TRANSACTIONS = True
IMPORT_EXPORT_SKIP_ADMIN_LOG = False

# Waffle (Feature Flags)
WAFFLE_CREATE_MISSING_FLAGS = True
WAFFLE_CREATE_MISSING_SWITCHES = True
WAFFLE_CREATE_MISSING_SAMPLES = True

# Health Check
HEALTH_CHECK = {
    'DISK_USAGE_MAX': 90,
    'MEMORY_MIN': 100,
}

# ============================================================================
# 24. EMAIL CONFIGURATION
# ============================================================================

if IS_PRODUCTION or IS_STAGING:
    EMAIL_BACKEND = 'django_ses.SESBackend'
    AWS_SES_REGION_NAME = os.environ.get('AWS_SES_REGION_NAME', 'eu-west-1')
    AWS_SES_REGION_ENDPOINT = f'email.{AWS_SES_REGION_NAME}.amazonaws.com'
    DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'advisories@kalro.go.ke')
    SERVER_EMAIL = os.environ.get('SERVER_EMAIL', 'system@kalro.go.ke')
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
    DEFAULT_FROM_EMAIL = 'kalro@localhost'
    SERVER_EMAIL = 'system@localhost'

ADMINS = [('KALRO ICT', admin_email) for admin_email in os.environ.get('ADMIN_EMAILS', '').split(',') if admin_email]

# ============================================================================
# 25. DATA PROTECTION ACT (KENYA) COMPLIANCE
# ============================================================================

# Encryption key for PII (should be set via environment variable in production)
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY', '')
if not ENCRYPTION_KEY and IS_PRODUCTION:
    raise ValueError("ENCRYPTION_KEY environment variable must be set in production")

# Data retention periods (in days)
DATA_RETENTION = {
    'farmer_data': 365 * 7,  # 7 years (legal requirement)
    'consent_records': 365 * 7,  # 7 years
    'advisory_logs': 365 * 3,  # 3 years
    'sms_logs': 365,  # 1 year
    'ussd_sessions': 90,  # 90 days
    'audit_logs': 365 * 7,  # 7 years
}

# Data anonymization settings
ANONYMIZE_DELETED_FARMERS = True
ANONYMIZATION_SALT = os.environ.get('ANONYMIZATION_SALT', SECRET_KEY[:32])

# ============================================================================
# 26. DEBUG TOOLBAR (Development Only)
# ============================================================================

if DEBUG:
    INSTALLED_APPS.append('debug_toolbar')
    MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')
    INTERNAL_IPS = ['127.0.0.1', 'localhost']
    
    DEBUG_TOOLBAR_CONFIG = {
        'SHOW_TOOLBAR_CALLBACK': lambda request: True,
        'IS_RUNNING_TESTS': False,
    }
    
    DEBUG_TOOLBAR_PANELS = [
        'debug_toolbar.panels.history.HistoryPanel',
        'debug_toolbar.panels.versions.VersionsPanel',
        'debug_toolbar.panels.timer.TimerPanel',
        'debug_toolbar.panels.settings.SettingsPanel',
        'debug_toolbar.panels.headers.HeadersPanel',
        'debug_toolbar.panels.request.RequestPanel',
        'debug_toolbar.panels.sql.SQLPanel',
        'debug_toolbar.panels.staticfiles.StaticFilesPanel',
        'debug_toolbar.panels.templates.TemplatesPanel',
        'debug_toolbar.panels.cache.CachePanel',
        'debug_toolbar.panels.signals.SignalsPanel',
        'debug_toolbar.panels.redirects.RedirectsPanel',
        'debug_toolbar.panels.profiling.ProfilingPanel',
    ]

# ============================================================================
# 27. PROMETHEUS METRICS
# ============================================================================

# PROMETHEUS_METRICS_EXPORT_PORT_RANGE = range(8001, 8050)
# PROMETHEUS_EXPORT_MIGRATIONS = False

PROMETHEUS_EXPORT_MIGRATIONS = False
PROMETHEUS_METRICS_EXPORT_PORT_RANGE = None

# ============================================================================
# 28. GRAPHQL JWT
# ============================================================================

GRAPHQL_JWT = {
    'JWT_VERIFY_EXPIRATION': True,
    'JWT_EXPIRATION_DELTA': timedelta(hours=1),
    'JWT_REFRESH_EXPIRATION_DELTA': timedelta(days=7),
    'JWT_LONG_RUNNING_REFRESH_TOKEN': True,
    'JWT_ALLOW_ANY_CLASSES': [
        'graphql_jwt.mutations.ObtainJSONWebToken',
        'graphql_jwt.mutations.Verify',
        'graphql_jwt.mutations.Refresh',
    ],
}

# ============================================================================
# 29. DJANGO ALLAUTH
# ============================================================================

ACCOUNT_AUTHENTICATION_METHOD = 'email'
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_EMAIL_VERIFICATION = 'mandatory'
ACCOUNT_LOGIN_ATTEMPTS_LIMIT = 5
ACCOUNT_LOGIN_ATTEMPTS_TIMEOUT = 300
ACCOUNT_LOGOUT_ON_PASSWORD_CHANGE = True
ACCOUNT_SESSION_REMEMBER = True
ACCOUNT_SIGNUP_PASSWORD_ENTER_TWICE = True
ACCOUNT_UNIQUE_EMAIL = True

SOCIALACCOUNT_PROVIDERS = {}

# ============================================================================
# 30. URL AND WSGI CONFIGURATION
# ============================================================================

ROOT_URLCONF = 'kalro_advisory_hub_backend.urls'
WSGI_APPLICATION = 'kalro_advisory_hub_backend.wsgi.application'

# ============================================================================
# 31. TESTING CONFIGURATION
# ============================================================================

if IS_TESTING:
    # Use faster password hasher for tests
    PASSWORD_HASHERS = [
        'django.contrib.auth.hashers.MD5PasswordHasher',
    ]
    
    # Disable throttling for tests
    REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = []
    
    # Use in-memory cache for tests
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        }
    }
    
    # Disable logging during tests
    LOGGING['loggers']['django']['handlers'] = []
    LOGGING['loggers']['apps']['handlers'] = []

# ============================================================================
# 32. MIGRATION MODULES
# ============================================================================

# Use custom migration modules for third-party apps if needed
# MIGRATION_MODULES = {}