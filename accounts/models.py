"""Модели пользователей LessonIZI.

Здесь описаны:
- User        — сам пользователь с ролью (ученик / репетитор)
- TutorProfile — анкета репетитора (образование, график 2/2, отпуск/больничный)
- StudentProfile — профиль ученика (класс / цель подготовки)
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse


class User(AbstractUser):
    """Пользователь платформы. У каждого ровно одна роль."""

    STUDENT = "student"
    TUTOR = "tutor"
    ROLE_CHOICES = [
        (STUDENT, "Ученик"),
        (TUTOR, "Репетитор"),
    ]

    role = models.CharField("Роль", max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    is_blocked = models.BooleanField("Заблокирован", default=False)

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_student(self):
        return self.role == self.STUDENT

    @property
    def is_tutor(self):
        return self.role == self.TUTOR


class TutorProfile(models.Model):
    """Анкета репетитора — то, что видят ученики в каталоге."""

    # Статус проверки анкеты администратором
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MODERATION_CHOICES = [
        (PENDING, "На проверке"),
        (APPROVED, "Одобрена"),
        (REJECTED, "Отклонена"),
    ]

    # График работы. »
    TWO_BY_TWO = "2/2"
    FIVE_BY_TWO = "5/2"
    FLEXIBLE = "flexible"
    SCHEDULE_CHOICES = [
        (TWO_BY_TWO, "2 дня через 2 дня (09:00–21:00)"),
        (FIVE_BY_TWO, "5 дней в неделю (09:00–21:00)"),
        (FLEXIBLE, "Свободный график"),
    ]

    # Формат занятий
    ONLINE = "online"
    OFFLINE = "offline"
    BOTH = "both"
    FORMAT_CHOICES = [
        (ONLINE, "Онлайн"),
        (OFFLINE, "Очно"),
        (BOTH, "Онлайн и очно"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="tutor_profile", verbose_name="Пользователь")
    slug = models.SlugField("Адрес (slug)", max_length=100, unique=True)
    bio = models.TextField("О себе", blank=True)
    education = models.CharField("Образование", max_length=255)
    experience_years = models.PositiveSmallIntegerField("Стаж (лет)", default=0)
    city = models.CharField("Город", max_length=100)
    format = models.CharField("Формат занятий", max_length=10, choices=FORMAT_CHOICES, default=ONLINE)

    # График: 2/2, 5/2 или свободный.
    # schedule_start_date — дата, с которой начинается цикл «2 через 2»
    # (например, первый рабочий день). Нужна, чтобы понять, какой день рабочий.
    work_schedule = models.CharField("График работы", max_length=10, choices=SCHEDULE_CHOICES, default=TWO_BY_TWO)
    schedule_start_date = models.DateField("Начало цикла графика", null=True, blank=True)

    # Временные статусы репетитора — на них в каталоге загорается плашка
    is_on_vacation = models.BooleanField("В отпуске", default=False)
    is_sick = models.BooleanField("На больничном", default=False)

    photo = models.ImageField("Фото", upload_to="tutor_photos/", blank=True, null=True)
    moderation_status = models.CharField("Статус проверки", max_length=10, choices=MODERATION_CHOICES, default=PENDING)
    moderation_comment = models.TextField("Комментарий модератора", blank=True)
    created_at = models.DateTimeField("Создана", auto_now_add=True)

    class Meta:
        verbose_name = "Анкета репетитора"
        verbose_name_plural = "Анкеты репетиторов"

    def __str__(self):
        return f"Анкета: {self.user}"

    def get_absolute_url(self):
        return reverse("catalog:tutor_detail", args=[self.slug])

    @property
    def status_label(self):
        """Какая плашка горит над анкетой (для шаблонов)."""
        if self.is_sick:
            return "На больничном"
        if self.is_on_vacation:
            return "В отпуске"
        return None

    @property
    def can_take_students(self):
        """Можно ли к нему записаться: анкета одобрена и он не в отпуске/на больничном."""
        return (self.moderation_status == self.APPROVED
                and not self.is_on_vacation
                and not self.is_sick)


class StudentProfile(models.Model):
    """Профиль ученика — класс или цель подготовки."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile", verbose_name="Пользователь")
    grade_or_goal = models.CharField("Класс / цель", max_length=100, help_text="Например: 9 класс, подготовка к ЕГЭ")
    city = models.CharField("Город", max_length=100, blank=True)

    class Meta:
        verbose_name = "Профиль ученика"
        verbose_name_plural = "Профили учеников"

    def __str__(self):
        return f"Профиль: {self.user}"