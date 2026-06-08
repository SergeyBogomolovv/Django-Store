"""
Настройки Django для проекта config (учебный интернет-магазин).

Современный подход: секреты и параметры окружения читаются из файла .env
через django-environ, а не хардкодятся в коде. См. .env.example.

Документация: https://docs.djangoproject.com/en/6.0/topics/settings/
"""

from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Окружение (.env) -------------------------------------------------------
env = environ.Env(
    DJANGO_DEBUG=(bool, False),
    DJANGO_ALLOWED_HOSTS=(list, ["127.0.0.1", "localhost"]),
)
# Читаем .env, если он есть (в продакшене переменные обычно задаются иначе).
environ.Env.read_env(BASE_DIR / ".env")

# DEBUG по умолчанию ВЫКЛЮЧЕН — продакшен должен «падать безопасно».
# Для локальной разработки DJANGO_DEBUG=True задаётся в .env.
DEBUG = env.bool("DJANGO_DEBUG", default=False)

# В режиме DEBUG разрешаем небезопасный ключ по умолчанию (удобно локально),
# а в продакшене SECRET_KEY обязателен — иначе явная ошибка вместо тихой дыры.
SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="django-insecure-dev-key-change-me" if DEBUG else "",
)
if not SECRET_KEY:
    raise ImproperlyConfigured(
        "Не задан DJANGO_SECRET_KEY. Укажите его в .env или переменных окружения."
    )

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")

# --- Приложения -------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Наше приложение
    "shop",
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

# В разработке статику раздаёт сам Django (runserver). В продакшене этим
# занимается WhiteNoise — добавляем его сразу после SecurityMiddleware.
if not DEBUG:
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Делает корзину доступной во всех шаблонах (например, в шапке).
                "shop.context_processors.cart",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# --- База данных ------------------------------------------------------------
# По умолчанию — SQLite. Через DATABASE_URL можно подключить PostgreSQL и др.
DATABASES = {
    "default": env.db_url(
        "DATABASE_URL",
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
    ),
}

# --- Пароли -----------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Локализация ------------------------------------------------------------
LANGUAGE_CODE = "ru-ru"  # админка и системные сообщения на русском
TIME_ZONE = "Europe/Moscow"  # при необходимости поменяйте под свой регион
USE_I18N = True
USE_TZ = True

# --- Статика и медиа --------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"  # сюда собирает collectstatic
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"  # сюда загружаются картинки товаров

# Современная настройка хранилищ (Django 4.2+) вместо STATICFILES_STORAGE.
# В разработке — простое хранилище (работает без collectstatic),
# в продакшене — WhiteNoise со сжатием и хешами в именах файлов.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Корзина ----------------------------------------------------------------
CART_SESSION_ID = "cart"

# --- Сообщения (messages framework) -----------------------------------------
# Сопоставление уровней с CSS-классами для вывода в шаблонах.
from django.contrib.messages import constants as messages  # noqa: E402

MESSAGE_TAGS = {
    messages.DEBUG: "secondary",
    messages.INFO: "info",
    messages.SUCCESS: "success",
    messages.WARNING: "warning",
    messages.ERROR: "danger",
}

# --- Безопасность в продакшене ----------------------------------------------
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31_536_000  # 1 год
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
