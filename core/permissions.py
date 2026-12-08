"""Проверка прав доступа.

Вместо того чтобы в каждой функции представления писать одно и то же
(«если пользователь не репетитор — отказ»), делаю один декоратор
и использую его везде. Так код не дублируется.
"""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


def role_required(*roles):
    """
    Декоратор: пускает только вошедших пользователей с нужной ролью.

    Пример:
        @role_required(User.TUTOR)
        def my_slots(request): ...
    """
    def decorator(view_function):
        @login_required  # сначала проверяем, что пользователь вообще вошёл
        @wraps(view_function)
        def check(request, *args, **kwargs):
            if request.user.role in roles:
                return view_function(request, *args, **kwargs)
            # Чужая роль — показываем страницу «нет доступа»
            return HttpResponseForbidden("Недостаточно прав для этой страницы.")
        return check
    return decorator


# Два готовых декоратора, чтобы в приложениях писать коротко
def student_required(view_function):
    return role_required("student")(view_function)


def tutor_required(view_function):
    return role_required("tutor")(view_function)