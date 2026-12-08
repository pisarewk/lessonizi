"""Правила отзывов: кто и когда может оставить отзыв, ответ репетитора."""
from django.core.exceptions import PermissionDenied, ValidationError

from bookings.models import LessonRequest

from .models import Review


def can_leave_review(student, lesson_request):
    """
    Проверяем все условия для отзыва. Возвращаем (можно ли, текст ошибки).
    Так удобнее и в представлении, и при тестировании.
    """
    if lesson_request.student_id != student.id:
        return False, "Это не ваша заявка."
    if lesson_request.status != LessonRequest.COMPLETED:
        return False, "Отзыв можно оставить только после проведённого занятия."
    if Review.objects.filter(lesson_request=lesson_request).exists():
        return False, "Вы уже оставили отзыв к этому занятию."
    return True, ""


def create_review(student, lesson_request, rating, comment):
    """Создать отзыв после всех проверок."""
    allowed, error = can_leave_review(student, lesson_request)
    if not allowed:
        raise ValidationError(error)

    # Ещё раз проверяем оценку (на всякий случай — вдруг обошли форму)
    if not (1 <= int(rating) <= 5):
        raise ValidationError("Оценка должна быть от 1 до 5.")

    return Review.objects.create(
        lesson_request=lesson_request, rating=rating, comment=comment)


def add_tutor_reply(tutor_profile, review, reply_text):
    """Репетитор отвечает на отзыв — только один раз и только на свой."""
    if review.lesson_request.tutor_id != tutor_profile.id:
        raise PermissionDenied("Это не отзыв о вашей работе.")
    if review.tutor_reply:
        raise ValidationError("Ответ уже оставлен — повторно ответить нельзя.")

    review.tutor_reply = reply_text
    review.save()
    return review