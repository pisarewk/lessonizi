from django.urls import path

from . import views

app_name = "reviews"

urlpatterns = [
    # Оставить отзыв к заявке (ученик)
    path("create/<int:request_id>/", views.review_create, name="create"),
    # Ответить на отзыв (репетитор)
    path("<int:pk>/reply/", views.review_reply, name="reply"),
]