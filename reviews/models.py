"""Отзыв о проведённом занятии.

Отзыв можно оставить ТОЛЬКО:
- ученику этой заявки,
- если заявка в статусе «проведена»,
- и только один (связь один-к-одному).
"""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from bookings.models import LessonRequest


class Review(models.Model):
    """Отзыв: оценка 1–5, текст и ответ репетитора."""

    lesson_request = models.OneToOneField(
        LessonRequest, on_delete=models.CASCADE,
        related_name="review", verbose_name="Занятие")

    rating = models.PositiveSmallIntegerField(
        "Оценка", validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="От 1 до 5 звёзд")

    comment = models.TextField("Отзыв", blank=True)
    tutor_reply = models.TextField("Ответ репетитора", blank=True)
    is_published = models.BooleanField("Опубликован", default=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-created_at"]

    def __str__(self):
        return (f"{self.lesson_request.student.user} → "
                f"{self.lesson_request.tutor.user}: {self.rating} ★")

    @property
    def stars(self):
        """Для шаблона: «★★★★☆»."""
        return "★" * self.rating + "☆" * (5 - self.rating)