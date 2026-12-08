"""Формы заявок: выбор предмета, слота и длительности занятия (45/60/90)."""
from django import forms
from django.utils import timezone

from schedule.models import TimeSlot

from .models import LessonRequest


class LessonRequestForm(forms.ModelForm):
    """
    Форма записи на занятие к конкретному репетитору.

    Важная защита: поля «предмет» и «слот» ограничены ЭТИМ репетитором
    (queryset задаётся в __init__), поэтому ученик не может выбрать
    чужой слот, даже если подменит данные в HTML.
    """

    class Meta:
        model = LessonRequest
        fields = ["tutor_subject", "slot", "duration", "message"]
        labels = {
            "tutor_subject": "Предмет",
            "slot": "Свободное время",
            "duration": "Длительность занятия",
            "message": "Сообщение репетитору (необязательно)",
        }
        widgets = {
            "duration": forms.RadioSelect(attrs={"class": "duration-radio"}),
            "message": forms.Textarea(attrs={"rows": 3,
                                    "placeholder": "Например: хочу подготовиться к ОГЭ"}),
        }

    def __init__(self, *args, tutor=None, **kwargs):
        super().__init__(*args, **kwargs)
        if "tutor_subject" in self.fields:
            self.fields["tutor_subject"].empty_label = "Выберите предмет"
        if "slot" in self.fields:
            self.fields["slot"].empty_label = "Выберите время"
        if "duration" in self.fields:
            # duration — это choices-поле; задаём choices явно,
            # без пустого ("", "...") элемента
            self.fields["duration"].choices = LessonRequest.DURATIONS

        if tutor is not None:
            # Предметы только этого репетитора, только активные
            self.fields["tutor_subject"].queryset = (
                tutor.subjects.filter(is_active=True).select_related("subject"))
            # Свободные будущие слоты только этого репетитора
            self.fields["slot"].queryset = TimeSlot.objects.filter(
                tutor=tutor, status=TimeSlot.FREE,
                start_at__gt=timezone.now(),
            ).order_by("start_at")

    def clean(self):
        cleaned = super().clean()
        tutor_subject = cleaned.get("tutor_subject")
        slot = cleaned.get("slot")
        duration = cleaned.get("duration")

        if tutor_subject and slot:
            # Предмет и слот — от одного репетитора
            if tutor_subject.tutor_id != slot.tutor_id:
                raise forms.ValidationError("Предмет и слот должны быть у одного репетитора.")

        if tutor_subject and duration:
            # Подписи длительности сразу с ценой.
            prices = {
                45: tutor_subject.price_45,
                60: tutor_subject.price_60,
                90: tutor_subject.price_90,
            }
            self.fields["duration"].choices = [
                (45, f"45 минут — {prices[45]:g} ₽"),
                (60, f"60 минут — {prices[60]:g} ₽"),
                (90, f"1 час 30 минут — {prices[90]:g} ₽"),
            ]

        return cleaned