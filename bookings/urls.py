from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    # Запись на занятие — только ученики
    path("create/<slug:tutor_slug>/", views.request_create, name="create"),

    # Списки заявок
    path("my/", views.my_requests, name="my_requests"),          # у ученика
    path("incoming/", views.incoming_requests, name="incoming"), # у репетитора

    # Действия (только POST)
    path("<int:pk>/accept/", views.request_accept, name="accept"),
    path("<int:pk>/reject/", views.request_reject, name="reject"),
    path("<int:pk>/complete/", views.request_complete, name="complete"),
    path("<int:pk>/cancel/", views.request_cancel, name="cancel"),
]