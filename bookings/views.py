"""Представления заявок: записаться, мои заявки, входящие, решения."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import TutorProfile
from core.permissions import student_required, tutor_required

from .forms import LessonRequestForm
from .models import LessonRequest
from .services import (accept_request, cancel_request, complete_request,
                        create_request, get_student_requests,
                        get_tutor_requests, reject_request)


@student_required
def request_create(request, tutor_slug):
    """Ученик записывается на занятие к репетитору."""
    tutor = get_object_or_404(TutorProfile, slug=tutor_slug)

    if not tutor.can_take_students:
        # Репетитор в отпуске / на больничном — записаться нельзя
        return render(request, "bookings/request_unavailable.html", {"tutor": tutor})

    form = LessonRequestForm(request.POST or None, tutor=tutor)

    if request.method == "POST" and form.is_valid():
        try:
            lesson_request = create_request(
                student=request.user.student_profile,
                tutor_subject=form.cleaned_data["tutor_subject"],
                slot=form.cleaned_data["slot"],
                duration=form.cleaned_data["duration"],
                message=form.cleaned_data["message"],
            )
            messages.success(
                request,
                f"Заявка отправлена! Занятие {lesson_request.lesson_start:%d.%m в %H:%M}, "
                f"длительность {lesson_request.duration} мин, цена {lesson_request.price:g} ₽.",
            )
            return redirect("bookings:my_requests")
        except Exception as error:
            form.add_error(None, error)

    return render(request, "bookings/request_form.html", {"form": form, "tutor": tutor})


@student_required
def my_requests(request):
    """Кабинет ученика: его заявки со статусами."""
    requests_list = get_student_requests(request.user.student_profile)
    return render(request, "bookings/my_requests.html", {"requests": requests_list})


@tutor_required
def incoming_requests(request):
    """Кабинет репетитора: входящие заявки + маленькая статистика."""
    tutor = request.user.tutor_profile
    requests_list = get_tutor_requests(tutor)

    # Простая статистика: сколько заявок в каждом статусе
    stats = {
        "new": requests_list.filter(status=LessonRequest.PENDING).count(),
        "accepted": requests_list.filter(status=LessonRequest.ACCEPTED).count(),
        "completed": requests_list.filter(status=LessonRequest.COMPLETED).count(),
        "now": timezone.now(),
    }

    return render(request, "bookings/incoming_requests.html", {
        "requests": requests_list,
        "stats": stats,
    })


# ── Действия по заявке (только POST-запросом) ───────────────


@tutor_required
def request_accept(request, pk):
    """Принять заявку."""
    lesson_request = get_object_or_404(LessonRequest, pk=pk)
    if request.method == "POST":
        try:
            accept_request(request.user.tutor_profile, lesson_request)
            messages.success(request, "Заявка принята.")
        except Exception as error:
            messages.error(request, str(error))
    return redirect("bookings:incoming")


@tutor_required
def request_reject(request, pk):
    """Отклонить заявку (слот освобождается)."""
    lesson_request = get_object_or_404(LessonRequest, pk=pk)
    if request.method == "POST":
        try:
            reject_request(request.user.tutor_profile, lesson_request)
            messages.success(request, "Заявка отклонена, слот свободен.")
        except Exception as error:
            messages.error(request, str(error))
    return redirect("bookings:incoming")


@tutor_required
def request_complete(request, pk):
    """Отметить занятие проведённым (после его окончания)."""
    lesson_request = get_object_or_404(LessonRequest, pk=pk)
    if request.method == "POST":
        try:
            complete_request(request.user.tutor_profile, lesson_request)
            messages.success(request, "Занятие отмечено проведённым. "
                                       "Теперь ученик может оставить отзыв.")
        except Exception as error:
            messages.error(request, str(error))
    return redirect("bookings:incoming")


def request_cancel(request, pk):
    """Отменить заявку может любой её участник (ученик или репетитор)."""
    lesson_request = get_object_or_404(LessonRequest, pk=pk)

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("accounts:login")
        try:
            cancel_request(request.user, lesson_request)
            messages.success(request, "Заявка отменена, слот свободен.")
        except Exception as error:
            messages.error(request, str(error))

    # Ученика возвращаем в его заявки, репетитора — во входящие
    if request.user.is_authenticated and request.user.is_tutor:
        return redirect("bookings:incoming")
    return redirect("bookings:my_requests")