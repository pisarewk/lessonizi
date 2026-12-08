"""Сигналы: когда создаётся User — автоматически создаём его профиль.

Так профиль никогда не «забывается»: зарегистрировался репетитором —
анкета сразу появилась (со статусом «на проверке»).
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import StudentProfile, TutorProfile, User


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """После сохранения нового User создаём профиль по его роли."""
    if not created:
        return  # профиль создаём только один раз 

    if instance.role == User.TUTOR:
        # slug делаем из username
        base_slug = instance.username.lower()
        slug = base_slug
        number = 1
        # если такой slug уже занят — добавляем номер
        while TutorProfile.objects.filter(slug=slug).exists():
            number += 1
            slug = f"{base_slug}-{number}"
        TutorProfile.objects.create(
            user=instance,
            slug=slug,
            education="",
        )

    elif instance.role == User.STUDENT:
        StudentProfile.objects.create(user=instance, grade_or_goal="")