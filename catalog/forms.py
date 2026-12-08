"""Формы каталога: фильтр поиска и добавление предмета репетитором."""
from django import forms

from .models import Subject, TutorSubject


class TutorFilterForm(forms.Form):
    """Фильтр каталога. Не связан с таблицами — обычная форма с полями.

    Данные приходят через GET: /catalog/?subject=math&price_min=500
    """

    LEVEL_CHOICES = [("", "Любой уровень")] + list(TutorSubject.LEVEL_CHOICES)
    FORMAT_CHOICES = [
        ("", "Любой формат"),
        ("online", "Онлайн"),
        ("offline", "Очно"),
    ]
    RATING_CHOICES = [
        ("", "Любой рейтинг"),
        ("4", "от 4 звезд"),
        ("4.5", "от 4.5 звезд"),
    ]

    subject = forms.ModelChoiceField(label="Предмет", queryset=Subject.objects.filter(is_active=True),
                                     required=False, empty_label="Любой предмет")
    level = forms.ChoiceField(label="Готовит к", choices=LEVEL_CHOICES, required=False)
    price_min = forms.IntegerField(label="Цена от", required=False, min_value=0,
                                   widget=forms.NumberInput(attrs={"placeholder": "от"}))
    price_max = forms.IntegerField(label="Цена до", required=False, min_value=0,
                                   widget=forms.NumberInput(attrs={"placeholder": "до"}))

    # Города подставляются из базы (список реальных городов репетиторов) —
    # так поиск по городу всегда точный и никто не ошибётся в написании
    city = forms.ChoiceField(label="Город", choices=[], required=False)

    fmt = forms.ChoiceField(label="Формат", choices=FORMAT_CHOICES, required=False)
    min_rating = forms.ChoiceField(label="Рейтинг", choices=RATING_CHOICES, required=False)

    def __init__(self, *args, city_choices=None, **kwargs):
        super().__init__(*args, **kwargs)
        if city_choices is not None:
            self.fields["city"].choices = city_choices

    def clean_price(self):
        """Проверка: если цена «до» меньше цены «от» — это ошибка."""
        price_min = self.cleaned_data.get("price_min")
        price_max = self.cleaned_data.get("price_max")
        if price_min is not None and price_max is not None and price_min > price_max:
            raise forms.ValidationError("Цена «от» больше цены «до» — проверьте фильтр.")


class TutorSubjectForm(forms.ModelForm):
    """Репетитор добавляет предмет: предмет + уровень + три цены."""

    class Meta:
        model = TutorSubject
        fields = ["subject", "level", "price_45", "price_60", "price_90"]
        labels = {
            "subject": "Предмет",
            "level": "Готовит к",
            "price_45": "Цена 45 минут (₽)",
            "price_60": "Цена 60 минут (₽)",
            "price_90": "Цена 90 минут (₽)",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Убираем пустой пункт "- Select an option -" из выпадающих списков.
        # Для subject (ModelChoiceField) — empty_label=None.
        # Для level (ChoiceField) — перезаписываем choices без пустого.
        if "subject" in self.fields:
            self.fields["subject"].empty_label = None
        if "level" in self.fields:
            self.fields["level"].choices = TutorSubject.LEVEL_CHOICES

    def clean_prices(self):
        """Все цены должны быть больше нуля."""
        for name in ("price_45", "price_60", "price_90"):
            price = self.cleaned_data.get(name)
            if price is not None and price <= 0:
                raise forms.ValidationError("Цена должна быть больше нуля.")
        # Цены должны расти вместе с длительностью (45 ≤ 60 ≤ 90)
        p45, p60, p90 = (self.cleaned_data.get("price_45"),
                         self.cleaned_data.get("price_60"),
                         self.cleaned_data.get("price_90"))
        if None not in (p45, p60, p90) and not (p45 <= p60 <= p90):
            raise forms.ValidationError("Цены должны расти: 45 мин ≤ 60 мин ≤ 90 мин.")

    def clean(self):
        cleaned_data = super().clean()
        self.clean_prices()

        # Репетитор задаётся в представлении (это владелец кабинета),
        # здесь проверяем только дубль «предмет + уровень»
        subject = cleaned_data.get("subject")
        level = cleaned_data.get("level")
        if subject and level:
            exists = (TutorSubject.objects
                      .filter(subject=subject, level=level)
                      .exclude(pk=self.instance.pk)
                      .exists())
            if exists:
                raise forms.ValidationError("Такое предложение уже добавлено.")

        return cleaned_data