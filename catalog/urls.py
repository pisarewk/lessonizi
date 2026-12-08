from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    # Каталог и страница репетитора — открыты всем
    path("", views.tutor_list, name="tutor_list"),
    path("tutor/<slug:slug>/", views.tutor_detail, name="tutor_detail"),

    # Избранное — только для учеников
    path("favorites/", views.favorite_list, name="favorite_list"),
    path("favorite/<int:tutor_id>/toggle/", views.favorite_toggle, name="favorite_toggle"),

    # Управление предметами — только для репетиторов
    path("subject/add/", views.subject_add, name="subject_add"),
    path("subject/<int:pk>/delete/", views.subject_delete, name="subject_delete"),
]