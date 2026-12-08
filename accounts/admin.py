"""Админка: пользователи и анкеты."""
from django.contrib import admin
from django.utils.html import format_html

from .models import StudentProfile, TutorProfile, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "role", "phone", "is_blocked", "is_active"]
    list_filter = ["role", "is_blocked", "is_active"]
    search_fields = ["username", "email", "phone"]
    actions = ["block_users", "unblock_users"]

    def block_users(self, request, queryset):
        """Действие: заблокировать выбранных пользователей."""
        queryset.update(is_blocked=True)
        self.message_user(request, "Пользователи заблокированы.")
    block_users.short_description = "Заблокировать"

    def unblock_users(self, request, queryset):
        queryset.update(is_blocked=False)
        self.message_user(request, "Пользователи разблокированы.")
    unblock_users.short_description = "Разблокировать"


@admin.register(TutorProfile)
class TutorProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "city", "work_schedule", "status_badge", "moderation_status"]
    list_filter = ["moderation_status", "is_on_vacation", "is_sick", "work_schedule", "city"]
    search_fields = ["user__username", "city"]
    actions = ["approve", "reject"]

    def status_badge(self, obj):
        """ плашка статуса: зелёный / красный / жёлтый."""
        if obj.is_sick:
            return format_html('<b style="color:#dc2626">на больничном</b>')
        if obj.is_on_vacation:
            return format_html('<b style="color:#d97706">в отпуске</b>')
        return format_html('<span style="color:#059669">работает</span>')
    status_badge.short_description = "Статус"

    def approve(self, request, queryset):
        """Одобрить анкеты — они появятся в каталоге."""
        queryset.update(moderation_status=TutorProfile.APPROVED)
        self.message_user(request, "Анкеты одобрены и опубликованы.")
    approve.short_description = "Одобрить анкеты"

    def reject(self, request, queryset):
        queryset.update(moderation_status=TutorProfile.REJECTED)
        self.message_user(request, "Анкеты отклонены.")
    reject.short_description = "Отклонить анкеты"


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "grade_or_goal", "city"]
    search_fields = ["user__username"]