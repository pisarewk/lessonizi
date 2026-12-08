"""Каталог: предметы, предложения репетиторов, избранное.

Здесь важные детали по заданию:
- Репетитор ведёт предметы и сам назначает цены на 45, 60 и 90 минут.
- У каждого предложения указано, к чему готовит репетитор (ЕГЭ, ОГЭ, ...).
"""
from django.db import models

from accounts.models import StudentProfile, TutorProfile


class Subject(models.Model):
    """Справочник предметов (математика, физика, английский...)."""

    SCHOOL = "school"
    LANGUAGE = "language"
    UNIVERSITY = "university"
    CATEGORY_CHOICES = [
        (SCHOOL, "Школьный предмет"),
        (LANGUAGE, "Иностранный язык"),
        (UNIVERSITY, "Вузовский предмет"),
    ]

    name = models.CharField("Название", max_length=100, unique=True)
    slug = models.SlugField("Адрес (slug)", max_length=100, unique=True)
    category = models.CharField("Категория", max_length=10, choices=CATEGORY_CHOICES, default=SCHOOL)
    is_active = models.BooleanField("Активный", default=True)

    class Meta:
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class TutorSubject(models.Model):
    """«Репетитор ведёт предмет»: предмет + уровень + цены по длительности.

    Именно здесь живут цены, которые репетитор задаёт сам.
    """
    SCHOOL = "school"
    OGE = "oge"
    EGE = "ege"
    UNIVERSITY = "university"
    LANGUAGE = "language"
    LEVEL_CHOICES = [
        (SCHOOL, "Школьная программа"),
        (OGE, "Подготовка к ОГЭ"),
        (EGE, "Подготовка к ЕГЭ"),
        (UNIVERSITY, "Помощь студентам (вуз)"),
        (LANGUAGE, "Разговорный язык"),
    ]

    tutor = models.ForeignKey(TutorProfile, on_delete=models.CASCADE,
                              related_name="subjects", verbose_name="Репетитор")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE,
                                 related_name="tutor_offers", verbose_name="Предмет")

    # К чему готовит репетитор: ЕГЭ, ОГЭ, школьная программа и т.д.
    level = models.CharField("Готовит к", max_length=20, choices=LEVEL_CHOICES, default=SCHOOL)

    # Три цены — по трём длительностям занятия. Репетитор заполняет сам.
    # Например, квалифицированный репетитор поставит цены выше.
    price_45 = models.DecimalField("Цена 45 мин (₽)", max_digits=8, decimal_places=2)
    price_60 = models.DecimalField("Цена 60 мин (₽)", max_digits=8, decimal_places=2)
    price_90 = models.DecimalField("Цена 90 мин (₽)", max_digits=8, decimal_places=2)

    is_active = models.BooleanField("Активно", default=True)

    class Meta:
        verbose_name = "Предмет репетитора"
        verbose_name_plural = "Предметы репетиторов"
        # Один и тот же предмет на одном уровне — только один раз
        unique_together = ["tutor", "subject", "level"]

    def __str__(self):
        return f"{self.tutor.user} — {self.subject} ({self.get_level_display()})"

    def price_for(self, duration):
        """Вернуть цену для нужной длительности занятия (45, 60 или 90 минут)."""
        if duration == 45:
            return self.price_45
        if duration == 60:
            return self.price_60
        if duration == 90:
            return self.price_90
        raise ValueError(f"Нет такой длительности: {duration}")

    def price_display(self):
        """Строка для шаблонов: «от 900 ₽ за 45 минут» (без копеек)."""
        return f"от {self.price_45:g} ₽ / 45 мин"


class Favorite(models.Model):
    """Избранное: ученик сохраняет понравившихся репетиторов."""

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE,
                                related_name="favorites", verbose_name="Ученик")
    tutor = models.ForeignKey(TutorProfile, on_delete=models.CASCADE,
                                related_name="favorited_by", verbose_name="Репетитор")
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)

    class Meta:
        verbose_name = "Избранное"
        verbose_name_plural = "Избранное"
        # Один и тот же репетитор — один раз в списке одного ученика
        unique_together = ["student", "tutor"]

    def __str__(self):
        return f"{self.student.user} → {self.tutor.user}"