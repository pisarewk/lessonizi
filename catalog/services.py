"""Сервисный слой каталога: поиск репетиторов, рейтинг, избранное.

Здесь лежат «сложные» запросы к базе, чтобы представления оставались
простыми: view собирает фильтры из GET-параметров вызов.
"""
from django.db.models import Avg, Count, Q
from django.db.models.query import QuerySet

from .models import Favorite, Subject, TutorSubject
from accounts.models import TutorProfile


def get_tutors_with_rating():
    """
    Все одобренные анкеты + средняя оценка + число отзывов.

    Рейтинг мы НЕ храним в таблице: считаем на лету через Avg и Count
    по отзывам. Так цифра всегда совпадает с реальными отзывами.

    Цепочка связей:
    анкета → предметы (TutorSubject) → заявки (LessonRequest) → отзывы (Review)
    """
    return (TutorProfile.objects
            .filter(moderation_status=TutorProfile.APPROVED)
            .annotate(
                avg_rating=Avg("subjects__requests__review__rating"),
                reviews_count=Count("subjects__requests__review"),
            )
            .select_related("user")
            .prefetch_related("subjects__subject")
            .distinct())


def search_tutors(form):
    """
    Поиск репетиторов по фильтрам.

    form — форма TutorFilterForm, у которой вызвали is_valid().
    Все значения достаём из form.cleaned_data (это проверенные данные).
    Пустые значения — пропускаем.
    """
    # Данные из формы (после is_valid()); если форма не заполнена — пустой словарь
    data = form.cleaned_data if getattr(form, "cleaned_data", None) else {}

    tutors = get_tutors_with_rating()

    # 1. Предмет: «репетиторы, у которых есть этот предмет»
    subject = data.get("subject")
    if subject:
        tutors = tutors.filter(
            subjects__subject=subject,
            subjects__is_active=True,
        )

    # 2. Цена. Сравниваем цену часа (60 минут) — так честнее сравнивать.
    price_min = data.get("price_min")
    if price_min:
        tutors = tutors.filter(subjects__price_60__gte=price_min)

    price_max = data.get("price_max")
    if price_max:
        tutors = tutors.filter(subjects__price_60__lte=price_max)

    # 3. Уровень подготовки: ЕГЭ, ОГЭ и т.д.
    level = data.get("level")
    if level:
        tutors = tutors.filter(subjects__level=level)

    # 4. Город
    city = data.get("city")
    if city:
        # iexact — без учёта регистра, чтобы «москва» находило «Москва»
        tutors = tutors.filter(city__iexact=city.strip())

    # 5. Формат занятий (онлайн / очно)
    fmt = data.get("fmt")
    if fmt:
        # «both» подходит и онлайн- и очным ученикам,
        # поэтому объединяем условия через Q (логическое ИЛИ)
        tutors = tutors.filter(Q(format=fmt) | Q(format=TutorProfile.BOTH))

    # 6. Минимальный рейтинг — уже по аннотированному полю avg_rating
    min_rating = data.get("min_rating")
    if min_rating:
        tutors = tutors.filter(avg_rating__gte=float(min_rating))

    return tutors


def sort_tutors(tutors, sort):
    """Сортировка каталога: по рейтингу, цене или стажу."""
    if sort == "price":
        return tutors.order_by("subjects__price_60").distinct()
    if sort == "experience":
        return tutors.order_by("-experience_years")
    # по умолчанию — по рейтингу (высокий — выше), затем по стажу
    return tutors.order_by("-avg_rating", "-experience_years")


def mark_favorites(tutors, student):
    """Пометить карточки: какие репетиторы уже в избранном у ученика."""
    if student is None:
        return tutors
    favorite_ids = set(Favorite.objects.filter(student=student).values_list("tutor_id", flat=True))
    for tutor in tutors:
        tutor.in_favorites = tutor.id in favorite_ids
    return tutors


def toggle_favorite(student, tutor):
    """Добавить репетитора в избранное или убрать (переключатель).

    Возвращает True, если после нажатия он В избранном.
    """
    favorite = Favorite.objects.filter(student=student, tutor=tutor).first()
    if favorite:
        favorite.delete()
        return False
    Favorite.objects.create(student=student, tutor=tutor)
    return True


def get_favorite_tutors(student):
    """Список избранных репетиторов ученика (с рейтингом)."""
    favorites = (Favorite.objects
                 .filter(student=student)
                 .select_related("tutor__user"))
    tutors = get_tutors_with_rating().filter(
        id__in=[f.tutor_id for f in favorites]
    )
    return mark_favorites(tutors, student)


def get_tutor_subjects(tutor):
    """Активные предметы репетитора с ценами — для его страницы."""
    return (TutorSubject.objects
            .filter(tutor=tutor, is_active=True)
            .select_related("subject"))


def get_all_subjects():
    """Все активные предметы — для выпадающего списка фильтра."""
    return Subject.objects.filter(is_active=True)