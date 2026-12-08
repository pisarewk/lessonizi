from django.contrib import admin

from .models import LessonRequest


@admin.register(LessonRequest)
class LessonRequestAdmin(admin.ModelAdmin):
    list_display = ["student", "tutor", "lesson_start", "duration", "price", "status"]
    list_filter = ["status", "duration"]
    search_fields = ["student__user__username", "tutor_subject__tutor__user__username"]
    date_hierarchy = "lesson_start"