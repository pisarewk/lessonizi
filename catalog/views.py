"""Представления каталога: список репетиторов, страница анкеты, избранное."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import TutorProfile
from core.permissions import student_required, tutor_required
from reviews.models import Review
from schedule.models import TimeSlot

from .forms import TutorFilterForm, TutorSubjectForm
from .models import Favorite, TutorSubject
from .services import (get_all_subjects, get_favorite_tutors,
                       get_tutor_subjects, mark_favorites, search_tutors,
                       sort_tutors, toggle_favorite)


def tutor_list(request):
    """Каталог репетиторов: фильтры, сортировка, пагинация."""
    # Список городов берём из одобренных анкет — показываем только те,
    # где реально есть репетиторы. «online» красиво переименуем.
    cities = (TutorProfile.objects
              .filter(moderation_status=TutorProfile.APPROVED)
              .exclude(city="")
              .values_list("city", flat=True)
              .distinct()
              .order_by("city"))
    city_choices = [("", "Любой город")] + [
        (city, "Онлайн" if city.lower() == "online" else city) for city in cities
    ]

    form = TutorFilterForm(request.GET or None, city_choices=city_choices)
    form.is_valid()  # проверяем GET-параметры
    # после is_valid() заполненные значения лежат в form.cleaned_data
    tutors = search_tutors(form)
    tutors = sort_tutors(tutors, request.GET.get("sort", ""))

    # Пометка «уже в избранном» — если смотрит ученик
    student = None
    if request.user.is_authenticated and request.user.is_student:
        student = request.user.student_profile
    tutors = mark_favorites(tutors, student)

    # Пагинация: по 6 карточек на страницу
    paginator = Paginator(tutors, 6)
    page_number = request.GET.get("page")
    page = paginator.get_page(page_number)

    # Строка текущих фильтров — чтобы пагинация и сортировка
    # не сбрасывали уже выбранные условия (sort тоже убираем:
    # чипы сортировки добавляют его сами)
    get_params = request.GET.copy()
    get_params.pop("page", None)
    get_params.pop("sort", None)
    query_string = get_params.urlencode()

    return render(request, "catalog/tutor_list.html", {
        "page": page,
        "form": form,
        "subjects": get_all_subjects(),
        "sort": request.GET.get("sort", ""),
        "query_string": query_string,
    })


def tutor_detail(request, slug):
    """Страница репетитора: анкета, предметы с ценами, свободные слоты, отзывы."""
    tutor = get_object_or_404(
        TutorProfile.objects.select_related("user"),
        slug=slug,
    )

    subjects = get_tutor_subjects(tutor)

    # Свободные будущие слоты — чтобы сразу записаться
    slots = (TimeSlot.objects
             .filter(tutor=tutor, status=TimeSlot.FREE,
                     start_at__gte=timezone.now())
             .order_by("start_at"))

    # Отзывы к занятиям этого репетитора (только опубликованные)
    reviews = (Review.objects
               .filter(is_published=True,
                       lesson_request__tutor_subject__tutor=tutor)
               .select_related("lesson_request__student__user", "lesson_request__tutor_subject__subject")
               .order_by("-created_at"))

    # Считаем средний рейтинг вручную (простая арифметика, без агрегатов)
    ratings = [r.rating for r in reviews]
    avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else None

    # В избранном ли этот репетитор у текущего ученика
    in_favorites = False
    if request.user.is_authenticated and request.user.is_student:
        in_favorites = Favorite.objects.filter(
            student=request.user.student_profile, tutor=tutor).exists()

    return render(request, "catalog/tutor_detail.html", {
        "tutor": tutor,
        "subjects": subjects,
        "slots": slots,
        "reviews": reviews,
        "avg_rating": avg_rating,
        "in_favorites": in_favorites,
    })


@student_required
def favorite_toggle(request, tutor_id):
    """Кнопка «сердечко»: добавить/убрать из избранного. Только POST."""
    tutor = get_object_or_404(TutorProfile, pk=tutor_id)

    if request.method == "POST":
        added = toggle_favorite(request.user.student_profile, tutor)
        if added:
            messages.success(request, "Репетитор добавлен в избранное.")
        else:
            messages.info(request, "Репетитор убран из избранного.")
        # возвращаемся на страницу, с которой нажали кнопку
        return redirect(request.POST.get("next") or "catalog:tutor_list")

    return redirect("catalog:tutor_detail", slug=tutor.slug)


@student_required
def favorite_list(request):
    """Страница «Избранное» у ученика."""
    tutors = get_favorite_tutors(request.user.student_profile)
    return render(request, "catalog/favorites.html", {"tutors": tutors})


@tutor_required
def subject_add(request):
    """Репетитор добавляет предмет с ценами (45/60/90 минут)."""
    tutor = request.user.tutor_profile

    form = TutorSubjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        # Предмет ещё не сохранён — сначала подставляем владельца
        subject_offer = form.save(commit=False)
        subject_offer.tutor = tutor
        subject_offer.save()
        messages.success(request, f"Предмет «{subject_offer.subject}» добавлен.")
        return redirect("accounts:profile")

    return render(request, "catalog/subject_form.html", {"form": form})


@tutor_required
def subject_delete(request, pk):
    """Репетитор удаляет СВОЙ предмет. Чужой удалить не выйдет."""
    subject_offer = get_object_or_404(TutorSubject, pk=pk, tutor=request.user.tutor_profile)

    if request.method == "POST":
        subject_offer.is_active = False
        subject_offer.save()
        messages.success(request, "Предмет убран из анкеты.")
    return redirect("accounts:profile")