"""Формы отзывов: оценка + текст, и отдельная форма ответа репетитора."""
from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    """Отзыв ученика: звёзды 1–5 и текст."""

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        labels = {"rating": "Оценка", "comment": "Ваши впечатления"}
        widgets = {
            # Радиокнопки со звёздами: 1..5
            "rating": forms.RadioSelect(choices=[(1, "★"), (2, "★★"), (3, "★★★"),
                                                 (4, "★★★★"), (5, "★★★★★")]),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }


class ReviewReplyForm(forms.Form):
    """Ответ репетитора на отзыв — просто текстовое поле."""

    text = forms.CharField(label="Ваш ответ", max_length=1000,
                           widget=forms.Textarea(attrs={"rows": 2}))