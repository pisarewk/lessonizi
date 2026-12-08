from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),

    # Вход 
    path("login/", views.LessonIZILoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("profile/status/", views.toggle_status, name="toggle_status"),

    #Панель администратора 
    path("admin/", views.admin_panel, name="admin_panel"),
    path("admin/tutor/<int:tutor_pk>/", views.admin_moderate, name="admin_moderate"),
    path("admin/review/<int:review_pk>/", views.admin_review, name="admin_review"),
    path("admin/user/<int:user_pk>/", views.admin_block, name="admin_block"),
    path("admin/subject/<int:subject_pk>/", views.admin_subject, name="admin_subject"),
    path("admin/subject/add/", views.admin_subject_add, name="admin_subject_add"),
]