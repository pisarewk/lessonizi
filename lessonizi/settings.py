"""
Настройки проекта LessonIZI — платформа поиска репетиторов.

Пишу максимально просто (как учили на парах): SQLite для разработки,
один файл настроек. Для продакшена SECRET_KEY и БД выносят в .env.
"""
from pathlib import Path

# BASE_DIR — папка, где лежит этот файл (lessonizi/lessonizi/settings.py)
BASE_DIR = Path(__file__).resolve().parent.parent

# Секретный ключ. В учебном проекте можно оставить здесь,
# в настоящем продакшене его выносят в переменную окружения.
SECRET_KEY = "django-insecure-lessonizi-study-project-key-2026"

# True только на время разработки
DEBUG = True

ALLOWED_HOSTS = []  # при DEBUG=True разрешены localhost и 127.0.0.1


# ── Приложения ──────────────────────────────────────────────
INSTALLED_APPS = [
    # свои приложения
    "core",        # главная страница, общие права доступа
    "accounts",    # пользователи, роли, профили
    "catalog",     # предметы, анкеты репетиторов, избранное
    "schedule",    # слоты времени репетиторов
    "bookings",    # заявки на занятия
    "reviews",     # отзывы и ответы репетиторов

    # стандартные приложения Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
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

ROOT_URLCONF = "lessonizi.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Django ищет папки templates/ внутри каждого приложения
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

WSGI_APPLICATION = "lessonizi.wsgi.application"


# ── База данных ─────────────────────────────────────────────
# SQLite — простая файловая база, для учебного проекта хватает.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# ── Свой пользователь вместо стандартного ────────────────────
# Обязательно ДО первой миграции, чтобы таблица user создалась сразу нужной.
AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"      # куда отправлять не-вошедших
LOGIN_REDIRECT_URL = "core:home"  # куда после входа
LOGOUT_REDIRECT_URL = "core:home"  # куда после выхода


# ── Пароль ──────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ── Локализация ─────────────────────────────────────────────
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True


# ── Статика и загрузка файлов ───────────────────────────────
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]   # общие css/js проекта
STATIC_ROOT = BASE_DIR / "staticfiles"     # куда собирать для продакшена

MEDIA_URL = "media/"                       # фото репетиторов
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"