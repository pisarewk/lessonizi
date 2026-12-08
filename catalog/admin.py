from django.contrib import admin

from .models import Subject, TutorSubject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "category", "is_active"]
    list_filter = ["category", "is_active"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}  # slug заполняется сам из названия


@admin.register(TutorSubject)
class TutorSubjectAdmin(admin.ModelAdmin):
    list_display = ["tutor", "subject", "level", "price_45", "price_60", "price_90", "is_active"]
    list_filter = ["level", "is_active", "subject"]
    search_fields = ["tutor__user__username", "subject__name"]