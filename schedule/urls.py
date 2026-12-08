from django.urls import path

from . import views

app_name = "schedule"

urlpatterns = [
    # Управление расписанием — только для репетиторов
    path("manage/", views.slot_manage, name="slot_manage"),
    path("<int:pk>/cancel/", views.slot_cancel, name="slot_cancel"),
]