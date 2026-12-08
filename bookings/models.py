"""Заявка на занятие — сердце приложения.

Жизненный цикл заявки:
    новая (pending) → принята (accepted) → проведена (completed) → отзыв
    новая (pending) → отклонена (rejected)
    новая/принята   → отменена (учеником или репетитором)
"""
from datetime import timedelta

from django.db import models
from django.db.models import Q

from accounts.models import StudentProfile
from catalog.models import TutorSubject
from schedule.models import TimeSlot


class LessonRequest(models.Model):
    """Заявка ученика на занятие у репетитора."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    COMPLETED = "completed"
    CANCELLED_BY_STUDENT = "cancelled_by_student"
    CANCELLED_BY_TUTOR = "cancelled_by_tutor"
    STATUS_CHOICES = [
        (PENDING, "Новая"),
        (ACCEPTED, "Принята"),
        (REJECTED, "Отклонена"),
        (COMPLETED, "Проведена"),
        (CANCELLED_BY_STUDENT, "Отменена учеником"),
        (CANCELLED_BY_TUTOR, "Отменена репетитором"),
    ]

    # Длительности занятия: 45 минут, 60 минут и 1 час 30 минут (90)
    DURATIONS = [
        (45, "45 минут"),
        (60, "60 минут"),
        (90, "1 час 30 минут (90 минут)"),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE,
                               related_name="requests", verbose_name="Ученик")
    tutor_subject = models.ForeignKey(TutorSubject, on_delete=models.PROTECT,
                                      related_name="requests", verbose_name="Предмет")
    slot = models.ForeignKey(TimeSlot, on_delete=models.PROTECT,
                             related_name="requests", verbose_name="Слот")

    duration = models.PositiveSmallIntegerField("Длительность", choices=DURATIONS)

   
    price = models.DecimalField("Цена (₽)", max_digits=8, decimal_places=2)
    lesson_start = models.DateTimeField("Начало занятия")

    message = models.TextField("Сообщение репетитору", blank=True)
    status = models.CharField("Статус", max_length=25, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    decided_at = models.DateTimeField("Решение принято", null=True, blank=True)

    class Meta:
        verbose_name = "Заявка на занятие"
        verbose_name_plural = "Заявки на занятия"
        ordering = ["-created_at"]
        constraints = [
            
            models.UniqueConstraint(
                fields=["slot"],
                
                condition=Q(status__in=["pending", "accepted"]),
                name="one_active_request_per_slot",
            ),
        ]

    def __str__(self):
        return (f"{self.student.user} → {self.tutor_subject.tutor.user}, "
                f"{self.lesson_start:%d.%m %H:%M} ({self.get_status_display()})")

    @property
    def lesson_end(self):
        """Когда закончится занятие (начало + длительность)."""
        return self.lesson_start + timedelta(minutes=self.duration)

    @property
    def tutor(self):
        """Репетитор заявки (для удобных шаблонов)."""
        return self.tutor_subject.tutor

    @property
    def is_active(self):
        """Заявка «живая» — по ней ещё предстоит занятие."""
        return self.status in (self.PENDING, self.ACCEPTED)