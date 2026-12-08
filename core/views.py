"""Главная страница LessonIZI."""
from django.shortcuts import render

from catalog.models import TutorProfile
from catalog.services import get_tutors_with_rating


def home(request):
    """Главная: короткое описание + 4 последних одобренных репетитора."""
    # Лучшие репетиторы: берём одобренные анкеты, к ним сразу
    # прикладываем средний рейтинг и число отзывов (см. catalog/services.py)
    tutors = get_tutors_with_rating().order_by("-experience_years")[:4]
    context = {"tutors": tutors}
    return render(request, "core/home.html", context)