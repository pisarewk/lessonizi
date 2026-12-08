"""Главные адреса проекта LessonIZI.

Подключаю адреса каждого приложения в своей папке urls.py,
чтобы не складывать всё в один файл.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # path("admin/", admin.site.urls),  ← закомментировано: своя админка в accounts/
    path("", include("core.urls")),           # главная страница
    path("accounts/", include("accounts.urls")),
    path("catalog/", include("catalog.urls")),
    path("schedule/", include("schedule.urls")),
    path("bookings/", include("bookings.urls")),
    path("reviews/", include("reviews.urls")),
]

# В режиме разработки раздаём загруженные фото (media) прямо отсюда
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)