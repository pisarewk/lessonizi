"""Формы регистрации и профилей."""
from django import forms
from django.contrib.auth.forms import UserCreationForm

from catalog.models import Subject
from .models import StudentProfile, TutorProfile, User


class RegisterForm(UserCreationForm):
    """Регистрация: логин, почта, роль, телефон.

    Поле «role» рисуется в шаблоне register.html двумя большими
    плашками «Ученик» и «Учитель», здесь только валидация.
    """

    class Meta:
        model = User
        fields = ["username", "email", "phone", "role", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].widget = forms.RadioSelect()
        self.fields["role"].label = "Кто вы?"
        self.fields["role"].empty_label = None  
        self.fields["email"].label = "Электронная почта"
        self.fields["phone"].label = "Телефон (необязательно)"
        # Подсказки к полям пароля
        for name in ("username", "password1", "password2"):
            self.fields[name].help_text = None


class TutorProfileForm(forms.ModelForm):
    """Репетитор редактирует свою анкету."""

    class Meta:
        model = TutorProfile
        fields = ["bio", "education", "experience_years", "city", "format",
                  "work_schedule", "schedule_start_date", "photo"]
        labels = {
            "bio": "О себе",
            "education": "Образование",
            "experience_years": "Стаж (лет)",
            "city": "Город",
            "format": "Формат занятий",
            "work_schedule": "График работы",
            "schedule_start_date": "Начало цикла графика (для «2/2»)",
            "photo": "Фото",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Убираем пустые пункты 
        if "format" in self.fields:
            self.fields["format"].choices = TutorProfile.FORMAT_CHOICES
        if "work_schedule" in self.fields:
            self.fields["work_schedule"].choices = TutorProfile.SCHEDULE_CHOICES


class StudentProfileForm(forms.ModelForm):
    """Ученик редактирует свой профиль."""

    class Meta:
        model = StudentProfile
        fields = ["grade_or_goal", "city"]
        labels = {
            "grade_or_goal": "Класс / цель подготовки",
            "city": "Город",
        }


class SubjectForm(forms.ModelForm):
    """Админ добавляет предмет в справочник."""

    class Meta:
        model = Subject
        fields = ["name", "slug", "category", "is_active"]
        labels = {
            "name": "Название",
            "slug": "Адрес (slug)",
            "category": "Категория",
            "is_active": "Активен",
        }
        help_texts = {
            "slug": "Латиницей, без пробелов: например, math",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # выпадающего списка категории
        if "category" in self.fields:
            self.fields["category"].choices = Subject.CATEGORY_CHOICES