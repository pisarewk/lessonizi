"""Слоты времени репетитора.

Слот — это окно свободного времени, например «14 января, 15:00 — 18:00».
Ученик выбирает слот и длительность занятия (45/60/90 минут),
занятие обязано поместиться внутри слота.
"""
from django.db import models

from accounts.models import TutorProfile


class TimeSlot(models.Model):
    """Один интервал свободного времени репетитора."""

    FREE = "free"
    BOOKED = "booked"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (FREE, "Свободен"),
        (BOOKED, "Занят"),
        (CANCELLED, "Отменён"),
    ]

    tutor = models.ForeignKey(TutorProfile, on_delete=models.CASCADE,
                              related_name="slots", verbose_name="Репетитор")
    start_at = models.DateTimeField("Начало", help_text="Например: 2026-01-14 15:00")
    end_at = models.DateTimeField("Конец")
    status = models.CharField("Статус", max_length=10, choices=STATUS_CHOICES, default=FREE)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "Слот времени"
        verbose_name_plural = "Слоты времени"
        ordering = ["start_at"]

    def __str__(self):
        return (f"{self.tutor.user}: {self.start_at:%d.%m.%Y %H:%M}"
                f" — {self.end_at:%H:%M} ({self.get_status_display()})")

    @property
    def duration_hours(self):
        """Длина слота в часах — показываем в шаблонах."""
        seconds = (self.end_at - self.start_at).total_seconds()
        return round(seconds / 3600, 1)