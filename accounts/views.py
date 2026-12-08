"""Представления аккаунтов: регистрация, вход, профиль, кабинет репетитора.

Пишу обычные функции-представления: так проще читать код и объяснять его.
"""
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from catalog.models import Subject, TutorSubject
from reviews.models import Review

from .forms import RegisterForm, StudentProfileForm, SubjectForm, TutorProfileForm
from .models import StudentProfile, TutorProfile, User


def admin_required(view_function):
    """Декоратор: пускает только админов."""
    from functools import wraps
    @wraps(view_function)
    @login_required
    def check(request, *args, **kwargs):
        if request.user.role == "admin":
            return view_function(request, *args, **kwargs)
        messages.error(request, "Эта страница доступна только администратору.")
        return redirect("core:home")
    return check


class LessonIZILoginView(DjangoLoginView):
    """
    Свой вход. Django LoginView умеет входить, а мы:
    - запрещаем вход заблокированным пользователям (наше поле is_blocked);
    - после входа редиректим по роли: репетитора — в его кабинет,
      ученика — в его заявки, админа — в админку.
    """
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        user = form.get_user()
        #  is_blocked: блокируем вход даже если пароль верный
        if user.is_blocked:
            messages.error(self.request,
                "Ваш аккаунт заблокирован администратором. "
                "Свяжитесь с поддержкой, чтобы восстановить доступ.")
            return redirect("accounts:login")

        # Передаём пользователя в login() — Django ставит сессию
        login(self.request, user)
        messages.success(self.request, f"С возвращением, {user.username}!")
        return redirect(self.get_success_url())

    def get_success_url(self):
        user = self.request.user
        if not user.is_authenticated:
            return reverse_lazy("core:home")
        # Редирект по роли: каждому — его страницу
        if user.role == "tutor":
            return reverse_lazy("accounts:profile")
        if user.role == "student":
            return reverse_lazy("bookings:my_requests")
        return reverse_lazy("core:home")


def register(request):
    """Регистрация нового пользователя (ученик или репетитор)."""
    if request.user.is_authenticated:
        return redirect("core:home")

    form = RegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()          # создаём пользователя (профиль создаст сигнал)
        login(request, user)        # сразу входим после регистрации
        role_name = "репетитором" if user.is_tutor else "учеником"
        messages.success(request, f"Вы зарегистрированы как {role_name}!")
        # Репетитора  анкета
        if user.is_tutor:
            return redirect("accounts:profile_edit")
        return redirect("bookings:my_requests")

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    """Личный кабинет. Для ученика и репетитора — разные шаблоны."""
    if request.user.is_tutor:
        tutor = request.user.tutor_profile
        subjects = TutorSubject.objects.filter(tutor=tutor).select_related("subject")
        from bookings.models import LessonRequest
        from django.utils import timezone
        incoming = LessonRequest.objects.filter(
            tutor_subject__tutor=tutor,
            status__in=[LessonRequest.PENDING, LessonRequest.ACCEPTED],
            lesson_start__gte=timezone.now(),
        ).order_by("lesson_start")[:5]
        return render(request, "accounts/profile_tutor.html", {
            "tutor": tutor,
            "subjects": subjects,
            "incoming": incoming,
        })

    student = request.user.student_profile
    from bookings.models import LessonRequest
    from django.utils import timezone
    my_upcoming = LessonRequest.objects.filter(
        student=student,
        status__in=[LessonRequest.PENDING, LessonRequest.ACCEPTED],
        lesson_start__gte=timezone.now(),
    ).order_by("lesson_start")[:5]
    return render(request, "accounts/profile_student.html", {
        "student": student,
        "upcoming": my_upcoming,
    })


@login_required
def profile_edit(request):
    """
    Редактирование профиля. Здесь ученик и репетитор меняют:
    - email и телефон (на самом User);
    - профиль роли (анкету репетитора или данные ученика).

    Пароль меняется отдельно — на странице /accounts/password/.
    """
    user = request.user
    if user.is_tutor:
        tutor = user.tutor_profile
        tutor_form = TutorProfileForm(request.POST or None, request.FILES or None, instance=tutor)
    else:
        student = user.student_profile
        tutor_form = StudentProfileForm(request.POST or None, instance=student)

    if request.method == "POST":
        # Сначала обновим email/телефон прямо на User
        user.email = request.POST.get("email", user.email)
        user.phone = request.POST.get("phone", user.phone)
        if tutor_form.is_valid():
            user.save()
            tutor_form.save()
            messages.success(request, "Данные сохранены.")
            return redirect("accounts:profile")

    return render(request, "accounts/profile_edit.html", {
        "form": tutor_form,
        "user_obj": user,
    })


@login_required
def toggle_status(request):
    """Репетитор включает/выключает «В отпуске» или «На больничном».

    Обе кнопки — в кабинете. Обязательно POST-запрос.
    """
    if request.method != "POST":
        return redirect("accounts:profile")

    if not request.user.is_tutor:
        messages.error(request, "Статус доступен только репетитору.")
        return redirect("accounts:profile")

    tutor = request.user.tutor_profile
    what = request.POST.get("what")

    if what == "vacation":
        tutor.is_on_vacation = not tutor.is_on_vacation
        state = "отпуск" if tutor.is_on_vacation else "работа"
        messages.success(request, f"Статус изменён: {state}.")
    elif what == "sick":
        tutor.is_sick = not tutor.is_sick
        state = "больничный" if tutor.is_sick else "работа"
        messages.success(request, f"Статус изменён: {state}.")
    else:
        messages.error(request, "Неизвестный статус.")
        return redirect("accounts:profile")

    tutor.save()
    return redirect("accounts:profile")


# ── Панель администратора ──────────────────────────────────────

@admin_required
def admin_panel(request):
    """Главная страница админки: счётчики + модерация + отзывы + пользователи + предметы."""
    tutors = TutorProfile.objects.select_related("user")
    pending = tutors.filter(moderation_status=TutorProfile.PENDING).order_by("-created_at")
    rejected = tutors.filter(moderation_status=TutorProfile.REJECTED)
    approved_count = tutors.filter(moderation_status=TutorProfile.APPROVED).count()

    reviews_all = Review.objects.select_related("lesson_request__student__user",
    "lesson_request__tutor_subject__tutor__user")
    reviews = reviews_all.order_by("-created_at")[:20]
    reviews_hidden = reviews_all.filter(is_published=False).count()

    users = User.objects.all().order_by("username")
    subjects = Subject.objects.all().order_by("name")

    stats = {
        "tutors_total": tutors.count(),
        "tutors_pending": pending.count(),
        "tutors_approved": approved_count,
        "reviews_total": reviews_all.count(),
        "reviews_hidden": reviews_hidden,
    }
    return render(request, "accounts/admin_panel.html", {
        "stats": stats,
        "pending": pending,
        "rejected": rejected,
        "reviews": reviews,
        "users": users,
        "subjects": subjects,
    })


@admin_required
def admin_moderate(request, tutor_pk):
    """Одобрить или отклонить анкету репетитора. Только POST."""
    if request.method != "POST":
        return redirect("accounts:admin_panel")
    tutor = get_object_or_404(TutorProfile, pk=tutor_pk)
    action = request.POST.get("action")

    if action == "approve":
        tutor.moderation_status = TutorProfile.APPROVED
        tutor.moderation_comment = ""
        tutor.save()
        messages.success(request, f"Анкета «{tutor.user.username}» одобрена и появилась в каталоге.")
    elif action == "reject":
        tutor.moderation_status = TutorProfile.REJECTED
        tutor.moderation_comment = request.POST.get("comment", "").strip() or "Не указана причина."
        tutor.save()
        messages.info(request, f"Анкета «{tutor.user.username}» отклонена. Причина указана в кабинете репетитора.")
    return redirect("accounts:admin_panel")


@admin_required
def admin_review(request, review_pk):
    """Скрыть/показать отзыв. Только POST."""
    if request.method != "POST":
        return redirect("accounts:admin_panel")
    review = get_object_or_404(Review, pk=review_pk)
    action = request.POST.get("action")
    if action == "hide":
        review.is_published = False
        review.save()
        messages.info(request, "Отзыв скрыт с сайта.")
    elif action == "show":
        review.is_published = True
        review.save()
        messages.success(request, "Отзыв снова виден на сайте.")
    return redirect("accounts:admin_panel")


@admin_required
def admin_block(request, user_pk):
    """Заблокировать/разблокировать пользователя. Только POST."""
    if request.method != "POST":
        return redirect("accounts:admin_panel")
    u = get_object_or_404(User, pk=user_pk)
    if u.pk == request.user.pk:
        messages.error(request, "Себя блокировать нельзя.")
        return redirect("accounts:admin_panel")
    action = request.POST.get("action")
    if action == "block":
        u.is_blocked = True
        u.save()
        messages.warning(request, f"Пользователь {u.username} заблокирован — он не сможет войти.")
    elif action == "unblock":
        u.is_blocked = False
        u.save()
        messages.success(request, f"Пользователь {u.username} разблокирован.")
    return redirect("accounts:admin_panel")


@admin_required
def admin_subject(request, subject_pk):
    """Скрыть/показать предмет. Только POST."""
    if request.method != "POST":
        return redirect("accounts:admin_panel")
    subject = get_object_or_404(Subject, pk=subject_pk)
    action = request.POST.get("action")
    if action == "hide":
        subject.is_active = False
        subject.save()
        messages.info(request, f"Предмет «{subject.name}» скрыт из каталога.")
    elif action == "show":
        subject.is_active = True
        subject.save()
        messages.success(request, f"Предмет «{subject.name}» снова виден в каталоге.")
    return redirect("accounts:admin_panel")


@admin_required
def admin_subject_add(request):
    """Добавить предмет в справочник."""
    from .forms import SubjectForm 
    form = SubjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Предмет добавлен в справочник.")
        return redirect("accounts:admin_panel")
    return render(request, "accounts/admin_subject_form.html", {"form": form})