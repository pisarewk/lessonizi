"""Форма слота: репетитор вводит начало и конец (дата + время)."""
from django import forms
from django.utils import timezone

from .models import TimeSlot


class TimeSlotForm(forms.Form):
    """
    Обычная форма (не ModelForm): два поля с виджетами даты-времени.

    Проверки «рабочего времени» и пересечений — в services.validate_slot,
    здесь только базовая валидация полей.
    """

    start_at = forms.DateTimeField(
        label="Начало",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"],
    )
    end_at = forms.DateTimeField(
        label="Конец",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"],
    )

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_at")
        end = cleaned.get("end_at")

        if start and end:
            # Из формы приходит «наивное» время (без часового пояса).
            # Помечаем его московским поясом, чтобы Django сравнивал корректно.
            if timezone.is_naive(start):
                cleaned["start_at"] = timezone.make_aware(start)
            if timezone.is_naive(end):
                cleaned["end_at"] = timezone.make_aware(end)

            if cleaned["end_at"] <= cleaned["start_at"]:
                raise forms.ValidationError("Конец должен быть позже начала.")

        return cleaned