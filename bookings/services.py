"""Бизнес-логика заявок: создать, принять, отклонить, отменить, провести.


Главные правила:
1. Один слот — одна активная заявка 
2. Занятие должно поместиться в слот (начало + 45/60/90 минут ≤ конец слота).
3. Нельзя записаться к репетитору в отпуске или на больничном.
4. «Проведена» ставит только репетитор и только после окончания времени.
"""
from datetime import timedelta

from django.core.exceptions import ValidationError, PermissionDenied
from django.db import IntegrityError, transaction
from django.utils import timezone

from schedule.models import TimeSlot

from .models import LessonRequest


def _check_owner_tutor(tutor_profile, lesson_request):
    """Заявку решает только тот репетитор, к которому она пришла."""
    if lesson_request.tutor_subject.tutor_id != tutor_profile.id:
        raise PermissionDenied("Это не ваша заявка.")


def _check_owner_student(student_profile, lesson_request):
    """Отменить заявку может только её автор."""
    if lesson_request.student_id != student_profile.id:
        raise PermissionDenied("Это не ваша заявка.")


def create_request(student, tutor_subject, slot, duration, message=""):
    """
    Ученик записывается на занятие.

    Проверяем всё по порядку и понятным языком:
    """
    # 1. Репетитор принимает учеников? (не отпуск, не больничный, анкета одобрена)
    if not tutor_subject.tutor.can_take_students:
        raise ValidationError("Сейчас этот репетитор не принимает заявки "
                               "(отпуск или больничный).")

    # 2. Предложение активно?
    if not tutor_subject.is_active:
        raise ValidationError("Этот предмет сейчас не ведётся.")

    # 3. Слот — свободен и в будущем?
    if slot.status != TimeSlot.FREE:
        raise ValidationError("Этот слот уже занят.")
    if slot.start_at <= timezone.now():
        raise ValidationError("Этот слот уже прошёл.")

    # 4. Слот принадлежит тому же репетитору, что и предмет?
    if slot.tutor_id != tutor_subject.tutor_id:
        raise ValidationError("Слот и предмет принадлежат разным репетиторам.")

    # 5. Занятие помещается в слот?
    lesson_end = slot.start_at + timedelta(minutes=duration)
    if lesson_end > slot.end_at:
        raise ValidationError("Занятие не помещается в слот. "
                              "Выберите более длинный слот или короткое занятие.")

    # 6. Цена — по длительности, берём из предмета репетитора
    price = tutor_subject.price_for(duration)

    # 7. Уже есть активная заявка на этот слот (проверка до вставки,
    #    на случай гонки база сама не пустит вторую
    exists = LessonRequest.objects.filter(
        slot=slot,
        status__in=[LessonRequest.PENDING, LessonRequest.ACCEPTED],
    ).exists()
    if exists:
        raise ValidationError("На этот слот уже кто-то записался.")

    # Создаём заявку. atomic — всё или ничего: если что-то упадёт,
    # база останется в прежнем состоянии.
    try:
        with transaction.atomic():
            lesson_request = LessonRequest.objects.create(
                student=student,
                tutor_subject=tutor_subject,
                slot=slot,
                duration=duration,
                price=price,
                lesson_start=slot.start_at,
                message=message,
                status=LessonRequest.PENDING,
            )
            # Слот сразу помечаем занятым
            slot.status = TimeSlot.BOOKED
            slot.save()
    except IntegrityError:
        raise ValidationError("На этот слот уже кто-то записался (повторите позже).")

    return lesson_request


def accept_request(tutor_profile, lesson_request):
    """Репетитор принимает заявку: новая → принята, слот остаётся занятым."""
    _check_owner_tutor(tutor_profile, lesson_request)

    if lesson_request.status != LessonRequest.PENDING:
        raise ValidationError("Принять можно только новую заявку.")

    lesson_request.status = LessonRequest.ACCEPTED
    lesson_request.decided_at = timezone.now()
    lesson_request.save()
    return lesson_request


def reject_request(tutor_profile, lesson_request):
    """Репетитор отклоняет заявку: слот возвращается в «свободен»."""
    _check_owner_tutor(tutor_profile, lesson_request)

    if lesson_request.status != LessonRequest.PENDING:
        raise ValidationError("Отклонить можно только новую заявку.")

    lesson_request.status = LessonRequest.REJECTED
    lesson_request.decided_at = timezone.now()
    lesson_request.save()

    # Слот снова свободен — туда может записаться другой ученик
    lesson_request.slot.status = TimeSlot.FREE
    lesson_request.slot.save()
    return lesson_request


def cancel_request(user, lesson_request):
    """
    Отмена заявки. Кто отменил — тот и написан в статусе:
    «Отменена учеником» или «Отменена репетитором». Слот освобождается.
    """
    if user.is_student:
        _check_owner_student(user.student_profile, lesson_request)
        new_status = LessonRequest.CANCELLED_BY_STUDENT
    else:
        _check_owner_tutor(user.tutor_profile, lesson_request)
        new_status = LessonRequest.CANCELLED_BY_TUTOR

    if lesson_request.status not in (LessonRequest.PENDING, LessonRequest.ACCEPTED):
        raise ValidationError("Отменить можно только новую или принятую заявку.")

    lesson_request.status = new_status
    lesson_request.decided_at = timezone.now()
    lesson_request.save()

    lesson_request.slot.status = TimeSlot.FREE
    lesson_request.slot.save()
    return lesson_request


def complete_request(tutor_profile, lesson_request):
    """
    Репетитор отмечает занятие проведённым.

    Правило: только после того, как время занятия закончилось.
    Нельзя поставить «проведено» занятию из будущего.
    """
    _check_owner_tutor(tutor_profile, lesson_request)

    if lesson_request.status != LessonRequest.ACCEPTED:
        raise ValidationError("Провести можно только принятую заявку.")

    if lesson_request.lesson_end > timezone.now():
        raise ValidationError("Занятие ещё не прошло — дождитесь его окончания.")

    lesson_request.status = LessonRequest.COMPLETED
    lesson_request.decided_at = timezone.now()
    lesson_request.save()
    return lesson_request


def get_student_requests(student):
    """Заявки ученика: со всеми подсказками-связями, чтобы не делать лишних запросов."""
    return (LessonRequest.objects
            .filter(student=student)
            .select_related("tutor_subject__tutor__user",
                            "tutor_subject__subject",
                            "slot"))


def get_tutor_requests(tutor):
    """Заявки на адресата-репетитора (его входящие)."""
    return (LessonRequest.objects
            .filter(tutor_subject__tutor=tutor)
            .select_related("student__user",
                            "tutor_subject__subject",
                            "slot"))