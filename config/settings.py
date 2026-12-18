"""
Settings for the Stakeholder Satisfaction Survey.

Everything that differs between a laptop and the Ubuntu server is read from
environment variables, so the same code runs in both places.
"""
import os
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env(name, default=None):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return env(name, str(default)).lower() in ("1", "true", "yes", "on")


SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-insecure-key-change-me")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = [h for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",") if h]
CSRF_TRUSTED_ORIGINS = [o for o in env("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o]

INSTALLED_APPS = [
    # First, so survey/templates/admin/ can add the dashboard link to the admin.
    "survey",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

MIDDLEWARE = [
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
                "survey.context_processors.survey_meta",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# PostgreSQL on the server (set POSTGRES_DB); SQLite for local development.
if env("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("POSTGRES_DB"),
            "USER": env("POSTGRES_USER", ""),
            "PASSWORD": env("POSTGRES_PASSWORD", ""),
            "HOST": env("POSTGRES_HOST", "localhost"),
            "PORT": env("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": 60,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Africa/Harare"
USE_I18N = True
USE_TZ = True

# Serve the whole site under a path, e.g. DJANGO_URL_PREFIX=survey for
# https://zeda.co.zw/survey/ behind another server's nginx. Empty: site root.
URL_PREFIX = env("DJANGO_URL_PREFIX", "").strip("/")
STATIC_URL = f"/{URL_PREFIX}/static/" if URL_PREFIX else "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# A partly completed survey survives a closed tab for 3 days.
SESSION_COOKIE_AGE = 60 * 60 * 24 * 3
SESSION_SAVE_EVERY_REQUEST = True

if not DEBUG:
    # Serves the collected static files; runserver does this itself in DEBUG.
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    # Set DJANGO_SECURE_COOKIES=false only to test over plain http.
    SESSION_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE
    SECURE_CONTENT_TYPE_NOSNIFF = True

# ---------------------------------------------------------------------------
# Survey settings
# ---------------------------------------------------------------------------
SURVEY_CLOSES = date.fromisoformat(env("SURVEY_CLOSES", "2027-01-31"))
# Shared phones and depot tablets are common, so a device may submit a few
# responses; each email address may submit only one.
SURVEY_MAX_RESPONSES_PER_DEVICE = int(env("SURVEY_MAX_RESPONSES_PER_DEVICE", "3"))
# Secret mixed into the email hash so stored hashes cannot be reversed by
# guessing addresses. Keep it stable for the whole fieldwork period.
SURVEY_EMAIL_PEPPER = env("SURVEY_EMAIL_PEPPER", SECRET_KEY)

# Dashboard map tiles are fetched from OpenStreetMap once and kept here.
MAP_TILE_CACHE_DIR = Path(env("MAP_TILE_CACHE_DIR", str(BASE_DIR / "tile-cache")))

# Appended to CSS/JS links (?v=) so browsers fetch new files after a deploy.
ASSET_VERSION = env("ASSET_VERSION", "16")
