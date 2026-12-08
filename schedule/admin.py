from django.contrib import admin

from .models import TimeSlot


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ["tutor", "start_at", "end_at", "status"]
    list_filter = ["status", "tutor"]
    date_hierarchy = "start_at"