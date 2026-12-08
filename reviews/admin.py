from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["lesson_request", "rating", "stars", "is_published", "created_at", "has_reply"]
    list_filter = ["rating", "is_published"]
    search_fields = ["lesson_request__student__user__username"]
    actions = ["hide", "publish"]

    def has_reply(self, obj):
        return bool(obj.tutor_reply)
    has_reply.boolean = True
    has_reply.short_description = "Есть ответ"

    def hide(self, request, queryset):
        """Скрыть отзывы (не удалять — сохранить историю)."""
        queryset.update(is_published=False)
        self.message_user(request, "Отзывы скрыты с сайта.")
    hide.short_description = "Скрыть отзывы"

    def publish(self, request, queryset):
        queryset.update(is_published=True)
        self.message_user(request, "Отзывы опубликованы.")
    publish.short_description = "Опубликовать отзывы"