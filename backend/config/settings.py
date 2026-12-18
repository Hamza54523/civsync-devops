"""
Django settings for the CivSync backend.

All secrets and machine-specific values come from environment variables
(loaded from backend/.env during development). Never commit the .env file.
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_list(name: str, default: str = "") -> list[str]:
    """Read a comma-separated environment variable into a list."""
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


# --- Core security settings -------------------------------------------------
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]  # fails loudly if missing (intended)
DEBUG = os.getenv("DJANGO_DEBUG", "False") == "True"
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

# --- Applications -----------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "corsheaders",
    # CivSync modules (each one is split into api/ services/ data/ layers, see docs/ARCHITECTURE.md)
    "core",
    "accounts",    # WBS 5.1 Authentication
    "catalog",     # WBS 5.2 Configuration
    "reports",     # WBS 5.3 Citizen reporting
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# --- Database: PostgreSQL ---------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "civsync"),
        "USER": os.getenv("POSTGRES_USER", "civsync"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
        "HOST": os.getenv("POSTGRES_HOST", "localhost"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
    }
}

# --- Authentication ---------------------------------------------------------
# Custom user model with a role field. Must be set before the first migration.
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Django REST Framework --------------------------------------------------
# Deny by default: every API endpoint requires login unless a view
# explicitly allows public access (see NFR-01).
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    # Business-rule errors from the services layer become JSON in one place.
    "EXCEPTION_HANDLER": "core.api.exception_handler.civsync_exception_handler",
    # Rate limits: per IP address for public endpoints, per user for logged-in ones.
    "DEFAULT_THROTTLE_RATES": {
        "login": os.getenv("THROTTLE_LOGIN", "10/min"),
        "password_reset": os.getenv("THROTTLE_PASSWORD_RESET", "5/min"),
        "register": os.getenv("THROTTLE_REGISTER", "10/min"),
        "otp_verify": os.getenv("THROTTLE_OTP_VERIFY", "10/min"),
        "otp_resend": os.getenv("THROTTLE_OTP_RESEND", "5/min"),
        "report_submit": os.getenv("THROTTLE_REPORT_SUBMIT", "10/hour"),
    },
}

# --- Email verification one-time code (FR-36, proposed) ---------------------
OTP_EXPIRY_MINUTES = 10
OTP_MAX_ATTEMPTS = 5
OTP_RESEND_COOLDOWN_SECONDS = int(os.getenv("OTP_RESEND_COOLDOWN_SECONDS", "60"))

# --- Sessions, cookies and password reset ----------------------------------
SESSION_COOKIE_HTTPONLY = True        # JavaScript cannot read the session cookie
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 8      # log out after 8 hours
CSRF_COOKIE_SAMESITE = "Lax"          # React reads this cookie to send the CSRF header
SESSION_COOKIE_SECURE = not DEBUG     # cookies only over HTTPS when deployed
CSRF_COOKIE_SECURE = not DEBUG
PASSWORD_RESET_TIMEOUT = 60 * 60      # reset links expire after 1 hour
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

# --- Security headers ---------------------------------------------------------
X_FRAME_OPTIONS = "DENY"                    # the site cannot be shown inside another site's frame (clickjacking)
SECURE_CONTENT_TYPE_NOSNIFF = True          # browsers must not guess file types
SECURE_REFERRER_POLICY = "same-origin"
# HTTPS-only settings: switch on in production by setting these in .env
SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "False") == "True"
SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "0"))

# --- Email ------------------------------------------------------------------
# Development: emails are printed in the terminal running Django (no real email sent).
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "CivSync <no-reply@civsync.local>")

# --- CORS / CSRF (React dev server talks to this API) -----------------------
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", "http://localhost:5173")
CORS_ALLOW_CREDENTIALS = True
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS", "http://localhost:5173")

# --- Internationalisation ---------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

# --- Static and uploaded files ----------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Uploaded evidence photos are stored in MEDIA_ROOT but NOT published at MEDIA_URL:
# they are only served through permission-checked API views (reports/api/views.py).
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

# --- Citizen reports (WBS 5.3) -------------------------------------------------
# Map pins must be inside this box. Demo value: roughly Rawalpindi (approximate, not an official boundary).
REPORT_MAP_BOUNDS = {
    "south": float(os.getenv("MAP_SOUTH", "33.45")), "north": float(os.getenv("MAP_NORTH", "33.75")),
    "west": float(os.getenv("MAP_WEST", "72.90")), "east": float(os.getenv("MAP_EAST", "73.25")),
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Logging: security events go to the console and to logs/security.log --------
TESTING = "test" in sys.argv
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "{asctime} {levelname} {name} {message}", "style": "{"}},
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "plain"},
        "security_file": {"class": "logging.handlers.RotatingFileHandler", "filename": LOG_DIR / "security.log",
                          "maxBytes": 1_000_000, "backupCount": 3, "formatter": "plain", "encoding": "utf-8"},
    },
    "loggers": {
        "civsync.security": {"handlers": ["security_file"] + (["console"] if DEBUG and not TESTING else []),
                             "level": "INFO", "propagate": False},
    },
}

# SMTP email configuration
EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "False").lower() == "true"
EMAIL_TIMEOUT = 15

# Prometheus request monitoring
MIDDLEWARE.insert(0, "core.metrics.RequestMetricsMiddleware")

# HTTPS support behind a trusted reverse proxy
if os.getenv("DJANGO_TRUST_PROXY_SSL", "False") == "True":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
