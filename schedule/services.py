"""Проверки слотов: рабочие часы 9:00–21:00, график «2 через 2», пересечения.

По заданию: «учитель работает 2 через 2, с 9 утра до 9 вечера».
Поэтому:
- слот можно создать только на рабочий день (по графику репетитора),
- слот должен быть внутри дня с 09:00 до 21:00,
- слоты одного репетитора не должны пересекаться.
"""
from datetime import time

from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from accounts.models import TutorProfile
from .models import TimeSlot

# Рабочий день: с 9 утра до 9 вечера
WORK_DAY_START = time(9, 0)    # 09:00
WORK_DAY_END = time(21, 0)    # 21:00 (9 вечера)


def is_workday(tutor, date):
    """
    Проверить, рабочий ли это день для репетитора.

    График «2/2»: считаем полные дни от даты начала цикла.
    Дни 0 и 1 — рабочие, дни 2 и 3 — выходные, потом снова по кругу.
    То есть (номер_дня // 2) должно быть чётным.
    """
    if tutor.work_schedule == TutorProfile.FLEXIBLE:
        return True                      # свободный график — работает когда хочет
    if tutor.schedule_start_date is None:
        return True                      # дата цикла не задана — не мешаем

    if tutor.work_schedule == TutorProfile.TWO_BY_TWO:
        days_from_start = (date - tutor.schedule_start_date).days
        return (days_from_start // 2) % 2 == 0

    if tutor.work_schedule == TutorProfile.FIVE_BY_TWO:
        # понедельник..пятница — рабочие (0..4), суббота/воскресенье — выходные
        return date.weekday() < 5

    return True


def validate_slot(tutor, start_at, end_at, exclude_slot=None):
    """
    Все проверки слота. Если что-то не так — ValidationError с понятным текстом.

    exclude_slot нужен при редактировании, чтобы слот не «пересекался сам с собой».
    """
    now = timezone.now()

    # 1. Конец позже начала
    if end_at <= start_at:
        raise ValidationError("Конец слота должен быть позже начала.")

    # 2. Слот нельзя создать в прошлом
    if start_at <= now:
        raise ValidationError("Нельзя создать слот в прошлом.")

    # 3. Начало и конец — в один и тот же день
    #    (занятие не должно переноситься на другую ночь)
    if start_at.date() != end_at.date():
        raise ValidationError("Слот должен начинаться и заканчиваться в один день.")

    # 4. Рабочие часы: с 09:00 до 21:00 (по заданию — «с 9 утра до 9 вечера»)
    if start_at.time() < WORK_DAY_START or end_at.time() > WORK_DAY_END:
        raise ValidationError("Слот должен быть в рабочее время: с 09:00 до 21:00.")

    # 5. Рабочий день по графику репетитора (например, 2 через 2)
    if not is_workday(tutor, start_at.date()):
        raise ValidationError("Этот день — выходной по вашему графику работы.")

    # 6. Слот не должен пересекаться с другими слотами этого репетитора
    #    Пересечение: начало одного внутри другого или наоборот.
    overlap = (TimeSlot.objects
               .filter(tutor=tutor)
               .filter(start_at__lt=end_at, end_at__gt=start_at)
               .exclude(status=TimeSlot.CANCELLED))
    if exclude_slot is not None:
        overlap = overlap.exclude(pk=exclude_slot.pk)
    if overlap.exists():
        raise ValidationError("Слот пересекается с вашим другим слотом.")


def create_slot(tutor, start_at, end_at):
    """Создать слот после всех проверок."""
    validate_slot(tutor, start_at, end_at)
    return TimeSlot.objects.create(tutor=tutor, start_at=start_at, end_at=end_at)


def cancel_slot(tutor, slot):
    """
    Отменить слот. Нельзя отменить, если на него уже есть активная заявка
    (ученик мог бы остаться ни с чем) — сначала решите заявку.
    """
    from bookings.models import LessonRequest

    if slot.tutor_id != tutor.id:
        raise ValidationError("Это не ваш слот.")

    active_request = (LessonRequest.objects
                      .filter(slot=slot,
                              status__in=[LessonRequest.PENDING, LessonRequest.ACCEPTED])
                      .exists())
    if active_request:
        raise ValidationError("На этот слот уже есть заявка — сначала отклоните её.")

    slot.status = TimeSlot.CANCELLED
    slot.save()


def get_free_slots(tutor):
    """Свободные будущие слоты репетитора — для страницы ученику."""
    now = timezone.now()
    return (TimeSlot.objects
            .filter(tutor=tutor, status=TimeSlot.FREE,
                    start_at__gte=now)
            .order_by("start_at"))


def get_tutor_slots(tutor):
    """Все будущие слоты репетитора (для его страницы управления)."""
    now = timezone.now()
    return (TimeSlot.objects
            .filter(tutor=tutor, start_at__gte=now)
            .exclude(status=TimeSlot.CANCELLED)
            .order_by("start_at"))