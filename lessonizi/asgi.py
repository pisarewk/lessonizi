"""ASGI-точка входа (для асинхронного развёртывания)."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lessonizi.settings")
application = get_asgi_application()