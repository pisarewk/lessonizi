"""Представления отзывов: оставить отзыв, ответить на отзыв."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from bookings.models import LessonRequest
from core.permissions import student_required, tutor_required

from .forms import ReviewForm
from .services import add_tutor_reply, can_leave_review, create_review


@student_required
def review_create(request, request_id):
    """Ученик оставляет отзыв к СВОЕЙ проведённой заявке."""
    lesson_request = get_object_or_404(LessonRequest, pk=request_id)

    # Сразу проверяем права: только своя заявка + статус «проведена»
    allowed, error = can_leave_review(request.user.student_profile, lesson_request)
    if not allowed:
        messages.error(request, error)
        return redirect("bookings:my_requests")

    form = ReviewForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        try:
            create_review(
                student=request.user.student_profile,
                lesson_request=lesson_request,
                rating=form.cleaned_data["rating"],
                comment=form.cleaned_data["comment"],
            )
            messages.success(request, "Спасибо! Отзыв опубликован.")
            return redirect("bookings:my_requests")
        except Exception as err:
            form.add_error(None, err)

    return render(request, "reviews/review_form.html", {
        "form": form,
        "lesson_request": lesson_request,
    })


@tutor_required
def review_reply(request, pk):
    """Репетитор отвечает на отзыв (один раз)."""
    from .models import Review
    review = get_object_or_404(Review.objects.select_related(
        "lesson_request__student__user"), pk=pk)

    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        try:
            add_tutor_reply(request.user.tutor_profile, review, text)
            messages.success(request, "Ответ сохранён.")
        except Exception as error:
            messages.error(request, str(error))

    # Возвращаемся на страницу репетитора, где показан отзыв
    return redirect("catalog:tutor_detail", slug=review.lesson_request.tutor.slug)