"""Представления расписания: список слотов и их создание/отмена."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from core.permissions import tutor_required

from .forms import TimeSlotForm
from .models import TimeSlot
from .services import cancel_slot, create_slot, get_tutor_slots


@tutor_required
def slot_manage(request):
    """Страница репетитора: его слоты + форма создания нового."""
    tutor = request.user.tutor_profile
    slots = get_tutor_slots(tutor)

    form = TimeSlotForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        try:
            create_slot(tutor, form.cleaned_data["start_at"], form.cleaned_data["end_at"])
            messages.success(request, "Слот создан!")
            return redirect("schedule:slot_manage")
        except Exception as error:
            # validate_slot бросает ValidationError с понятным текстом —
            # просто показываем его под формой
            form.add_error(None, error)

    return render(request, "schedule/slot_manage.html", {
        "tutor": tutor,
        "slots": slots,
        "form": form,
    })


@tutor_required
def slot_cancel(request, pk):
    """Отмена слота. Только POST и только своего слота."""
    slot = get_object_or_404(TimeSlot, pk=pk)

    if request.method == "POST":
        try:
            cancel_slot(request.user.tutor_profile, slot)
            messages.success(request, "Слот отменён.")
        except Exception as error:
            messages.error(request, str(error))

    return redirect("schedule:slot_manage")