"""WSGI-точка входа (нужна для развёртывания на сервере)."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lessonizi.settings")
application = get_wsgi_application()