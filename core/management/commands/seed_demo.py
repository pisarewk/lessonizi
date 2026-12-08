"""
Команда для наполнения базы демонстрационными данными:

    python manage.py seed_demo

Создаёт администратора, 11 репетиторов (с настоящими русскими именами,
анкетами и фото), 3 учеников, предметы, слоты, заявки и отзывы.
"""
import os
from datetime import date, datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import StudentProfile, TutorProfile, User
from bookings.models import LessonRequest
from catalog.models import Subject, TutorSubject
from reviews.models import Review
from schedule.models import TimeSlot


def moscow(dt):
    """Превращаем «наивное» время в московское (для корректных записей в БД)."""
    if timezone.is_naive(dt):
        return timezone.make_aware(dt)
    return dt


# ── Предметы каталога ───────────────────────────────────────────
SUBJECTS_DATA = [
    ("Математика", "math", "school"),
    ("Физика", "physics", "school"),
    ("Английский язык", "english", "language"),
    ("Информатика", "it", "school"),
    ("Русский язык", "russian", "school"),
    ("Программирование", "programming", "university"),
    ("Химия", "chemistry", "school"),
    ("Биология", "biology", "school"),
    ("Немецкий язык", "german", "language"),
    ("Начальные классы", "primary", "school"),
    ("История", "history", "school"),
    ("Обществознание", "social", "school"),
]

# ── Репетиторы: имя, отчество, фамилия, город, стаж, образование ──
TUTORS_DATA = [
    {
        "username": "karpukhina", "slug": "karpukhina",
        "first": "Алла", "patronymic": "Григорьевна", "last": "Карпухина",
        "city": "Москва", "years": 21, "fmt": "both",
        "education": "МГУ им. М.В. Ломоносова, кандидат физико-математических наук",
        "bio": ("Кандидат физико-математических наук, доцент. Больше 20 лет готовлю к ЕГЭ "
                "по математике и профилированной физике. Мои ученики поступают в МГУ, МФТИ "
                "и ВШЭ. Умею объяснять сложное простыми словами."),
        "subjects": [("math", "ege"), ("math", "school")],
    },
    {
        "username": "katyushina", "slug": "katyushina",
        "first": "Людмила", "patronymic": "Афанасьевна", "last": "Катюшина",
        "city": "Санкт-Петербург", "years": 25, "fmt": "both",
        "education": "РГПУ им. А.И. Герцена, учитель высшей категории",
        "bio": ("Учитель высшей категории, 25 лет в школе. Веду русский язык от 5 класса "
                "до подготовки к ЕГЭ и ОГЭ. Спасаю от двоек: разбираем каждую ошибку, "
                "учимся писать изложения и сочинения без паники."),
        "subjects": [("russian", "oge"), ("russian", "ege")],
    },
    {
        "username": "karpechenko", "slug": "karpechenko",
        "first": "Лидия", "patronymic": "Михайловна", "last": "Карпеченко",
        "city": "Казань", "years": 12, "fmt": "online",
        "education": "МГЛУ, Кембриджский сертификат CPE (C2)",
        "bio": ("Преподаватель МГЛУ, держу Кембриджский сертификат C2. Готовлю к экзаменам "
                "и олимпиадам, веду разговорный английский для путешествий и работы. "
                "Занятие целиком на английском — с первого урока, но без стресса."),
        "subjects": [("english", "language"), ("english", "ege")],
    },
    {
        "username": "gorbacheva", "slug": "gorbacheva",
        "first": "Вера", "patronymic": "Александровна", "last": "Горбачева",
        "city": "Москва", "years": 9, "fmt": "both",
        "education": "МФТИ, факультет общей и прикладной физики",
        "bio": ("Выпускница Физтеха, 9 лет готовлю к ЕГЭ и олимпиадам по физике. "
                "Объясняю на бытовых примерах: от яблока Ньютона до того, почему "
                "самолёты летают. Люблю задачи «на подумать»."),
        "subjects": [("physics", "ege"), ("physics", "school")],
    },
    {
        "username": "asmolovskaya", "slug": "asmolovskaya",
        "first": "Ксения", "patronymic": "Владимировна", "last": "Асмоловская",
        "city": "Екатеринбург", "years": 6, "fmt": "online",
        "education": "УрФУ, институт информатики, куратор олимпиадных групп",
        "bio": ("Куратор школьных олимпиад по информатике. Python, алгоритмы, "
                "разбор задач с код-ревью. Веду от первого «Hello, world!» до побед "
                "в перечневых олимпиадах."),
        "subjects": [("it", "ege"), ("programming", "university")],
    },
    {
        "username": "belova", "slug": "belova",
        "first": "Наталья", "patronymic": "Игоревна", "last": "Белова",
        "city": "Новосибирск", "years": 14, "fmt": "online",
        "education": "НГУ, химический факультет, педагогический сертификат",
        "bio": ("14 лет веду химию так, чтобы было понятно и даже весело: опыты "
                "на видео, мнемоники для формул, разбор всех типов задач ЕГЭ. "
                "От «не люблю химию» до «мой любимый предмет»."),
        "subjects": [("chemistry", "ege")],
    },
    {
        "username": "zaytseva", "slug": "zaytseva",
        "first": "Ольга", "patronymic": "Петровна", "last": "Зайцева",
        "city": "Москва", "years": 18, "fmt": "both",
        "education": "МГЛУ им. Мориса Тореза, отделение немецкого языка",
        "bio": ("Доцент, 18 лет преподаю немецкий — от A1 до C1. Готовлю к экзаменам "
                "Goethe-Institut, помогаю с немецким для переезда и работы. "
                "На занятиях много живой речи и настоящих текстов."),
        "subjects": [("german", "language")],
    },
    {
        "username": "lavrentyeva", "slug": "lavrentyeva",
        "first": "Ирина", "patronymic": "Сергеевна", "last": "Лаврентьева",
        "city": "Нижний Новгород", "years": 17, "fmt": "both",
        "education": "ННГУ, механико-математический факультет",
        "bio": ("17 лет веду школьную математику со 2 по 9 класс. Закрываю пробелы "
                "за прошлые годы, помогаю полюбить слово «задача». Много практики "
                "и никакой зубрёжки."),
        "subjects": [("math", "school")],
    },
    {
        "username": "melnikova", "slug": "melnikova",
        "first": "Татьяна", "patronymic": "Викторовна", "last": "Мельникова",
        "city": "Самара", "years": 11, "fmt": "online",
        "education": "СамГУ, биологический факультет",
        "bio": ("Биология — это про жизнь, а не про параграф. 11 лет готовлю к ОГЭ "
                "и ЕГЭ: схемы, таблицы, разбор второй части задания. "
                "Поддерживаю интерес к природе и медицине."),
        "subjects": [("biology", "oge"), ("biology", "ege")],
    },
    {
        "username": "osipova", "slug": "osipova",
        "first": "Антонина", "patronymic": "Юрьевна", "last": "Осипова",
        "city": "online", "years": 23, "fmt": "online",
        "education": "МПГУ, учитель начальных классов, стаж 23 года",
        "bio": ("Начальные классы: все предметы, аккуратные тетради и первое "
                "«люблю учиться». Мягко и уверенно веду со 1 по 4 класс, "
                "настраиваю ребёнка на успех."),
        "subjects": [("primary", "school")],
    },
    {
        "username": "savelyeva", "slug": "savelyeva",
        "first": "Галина", "patronymic": "Дмитриевна", "last": "Савельева",
        "city": "Москва", "years": 19, "fmt": "both",
        "education": "МПГУ, исторический факультет, отличник народного просвещения",
        "bio": ("19 лет готовлю к ЕГЭ по истории и обществознанию. Учим не датам, "
                "а понимать причинно-следственные связи. Тренинг по написанию "
                "исторического сочинения и аргументов."),
        "subjects": [("history", "ege"), ("social", "ege")],
    },
]

# ── Ученики ────────────────────────────────────────────────────
STUDENTS_DATA = [
    ("petya", "Пётр", "Иванов", "9 класс, подготовка к ОГЭ", "Москва"),
    ("kate", "Катя", "Сидорова", "11 класс, подготовка к ЕГЭ", "Казань"),
    ("dasha", "Даша", "Попова", "Студентка 1 курса", "Санкт-Петербург"),
]


class Command(BaseCommand):
    help = "Наполняет базу демонстрационными данными LessonIZI"

    def handle(self, *args, **options):
        self.stdout.write("Создаю демонстрационные данные...")

        # ── Администратор ─────────────────────────────
        admin_user, _ = User.objects.get_or_create(
            username="admin",
            defaults=dict(email="admin@lessonizi.ru"),
        )
        admin_user.set_password("admin12345")
        admin_user.role = "admin"
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()
        self.stdout.write("  Администратор: admin / admin12345")

        # ── Предметы ──────────────────────────────────
        subjects = {}
        for name, slug, category in SUBJECTS_DATA:
            subject, _ = Subject.objects.get_or_create(
                slug=slug, defaults={"name": name, "category": category})
            subjects[slug] = subject
        self.stdout.write(f"  Предметы: {len(subjects)}")

        cycle_start = date.today()

        # ── Репетиторы ────────────────────────────────
        for data in TUTORS_DATA:
            # Пользователь
            user, _ = User.objects.get_or_create(
                username=data["username"],
                defaults=dict(
                    # Отчество кладём в имя: «Алла Григорьевна» — так отображается
                    # целиком «Алла Григорьевна Карпухина»
                    first_name=f"{data['first']} {data['patronymic']}",
                    last_name=data["last"],
                    role="tutor",
                    email=f"{data['username']}@lessonizi.ru",
                ),
            )
            # Пароль ставим всегда — даже если пользователь уже есть.
            # Так при перезапуске seed_demo пароли всегда известны.
            user.set_password("tutor12345")
            user.save()

            # Анкета. ВАЖНО: профиль уже мог создать сигнал post_save при
            # регистрации пользователя — тогда defaults у get_or_create
            # не сработают. Поэтому сначала get_or_create, потом явно
            # заполняем все поля и сохраняем.
            tutor, _ = TutorProfile.objects.get_or_create(user=user, slug=data["slug"])

            tutor.bio = data["bio"]
            tutor.education = data["education"]
            tutor.experience_years = data["years"]
            tutor.city = data["city"]
            tutor.format = data["fmt"]
            tutor.work_schedule = TutorProfile.TWO_BY_TWO
            tutor.schedule_start_date = cycle_start
            tutor.moderation_status = TutorProfile.APPROVED

            # Фото: файл скопирован в media/tutor_photos/<slug>.png
            photo_path = f"tutor_photos/{data['slug']}.png"
            photo_full = os.path.join("media", photo_path)
            if os.path.exists(photo_full):
                tutor.photo = photo_path

            tutor.save()

            # Предметы и цены (цены зависят от стажа/квалификации).
            # Округляем до чисел, кратных 50, — чтобы цены были красивыми:
            # например 900 ₽ вместо 875.00 ₽.
            base = 350 + data["years"] * 25           # базовая цена 45 минут
            price_45 = round(base / 50) * 50
            price_60 = round(base * 1.35 / 50) * 50   # 60 минут дороже
            price_90 = round(base * 1.85 / 50) * 50   # 90 минут ещё дороже
            for subject_slug, level in data["subjects"]:
                offer, _ = TutorSubject.objects.get_or_create(
                    tutor=tutor, subject=subjects[subject_slug], level=level,
                    defaults=dict(
                        price_45=price_45,
                        price_60=price_60,
                        price_90=price_90,
                        is_active=True,
                    ),
                )
                # get_or_create не обновляет существующие записи,
                # поэтому цены проставляем явно (актуально при перезапуске seed)
                offer.price_45 = price_45
                offer.price_60 = price_60
                offer.price_90 = price_90
                offer.save()

            # Слоты: ближайшие 10 дней, только рабочие по графику «2/2»
            for day_offset in range(10):
                slot_date = date.today() + timedelta(days=day_offset)
                days_from_start = (slot_date - cycle_start).days
                if (days_from_start // 2) % 2 != 0:
                    continue  # выходной по графику «2 через 2»
                # Два окна: утро и вечер (рабочий день 09:00–21:00)
                for start_hour, end_hour in [(9, 12), (15, 18)]:
                    start = moscow(datetime.combine(slot_date, time(start_hour, 0)))
                    end = moscow(datetime.combine(slot_date, time(end_hour, 0)))
                    TimeSlot.objects.get_or_create(
                        tutor=tutor, start_at=start, end_at=end,
                        defaults={"status": TimeSlot.FREE},
                    )

        self.stdout.write(f"  Репетиторы: {len(TUTORS_DATA)} (пароль tutor12345)")

        # ── Ученики ──────────────────────────────────
        for username, first, last, goal, city in STUDENTS_DATA:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults=dict(first_name=first, last_name=last,
                              role="student", email=f"{username}@lessonizi.ru"),
            )
            if not user.has_usable_password():
                user.set_password("student12345")
                user.save()

            # Профиль тоже мог создать сигнал — поэтому get_or_create + явное заполнение
            student, _ = StudentProfile.objects.get_or_create(user=user)
            student.grade_or_goal = goal
            student.city = city
            student.save()
        self.stdout.write(f"  Ученики: {len(STUDENTS_DATA)} (пароль student12345)")

        # ── Заявки и отзывы ─────────────────────────
        self._create_demo_requests()
        self._create_demo_reviews()

        self.stdout.write(self.style.SUCCESS(
            "Готово! Вход: admin/admin12345, репетиторы: tutor12345, ученики: student12345"))

    def _create_demo_requests(self):
        """Несколько заявок в разных статусах — для демонстрации конвейера."""
        petya = StudentProfile.objects.get(user__username="petya")
        kate = StudentProfile.objects.get(user__username="kate")

        # 1) Новая заявка (pending): Пётр → Карпухина, ЕГЭ математика
        tutor = TutorProfile.objects.get(slug="karpukhina")
        offer = TutorSubject.objects.get(tutor=tutor, level="ege")
        slot = (TimeSlot.objects.filter(tutor=tutor, status=TimeSlot.FREE)
                .order_by("start_at").first())
        if slot and not LessonRequest.objects.filter(slot=slot).exists():
            LessonRequest.objects.create(
                student=petya, tutor_subject=offer, slot=slot,
                duration=90, price=offer.price_90,
                lesson_start=slot.start_at,
                message="Хочу набрать 80+ на ЕГЭ по профильной математике.")
            slot.status = TimeSlot.BOOKED
            slot.save()

        # 2) Принятая заявка (accepted): Катя → Карпеченко, английский
        tutor2 = TutorProfile.objects.get(slug="karpechenko")
        offer2 = TutorSubject.objects.filter(tutor=tutor2).first()
        yesterday = date.today() - timedelta(days=1)
        slot2, _ = TimeSlot.objects.get_or_create(
            tutor=tutor2,
            start_at=moscow(datetime.combine(yesterday, time(10, 0))),
            end_at=moscow(datetime.combine(yesterday, time(13, 0))),
            defaults={"status": TimeSlot.BOOKED},
        )
        LessonRequest.objects.get_or_create(
            student=kate, tutor_subject=offer2, slot=slot2,
            defaults=dict(
                duration=60, price=offer2.price_60,
                lesson_start=slot2.start_at,
                message="Разговорный английский перед поездкой в Лондон.",
                status=LessonRequest.ACCEPTED,
            ),
        )

    def _create_demo_reviews(self):
        """Отзыв на прошедшее занятие — чтобы в каталоге был рейтинг."""
        kate = StudentProfile.objects.get(user__username="kate")
        dasha = StudentProfile.objects.get(user__username="dasha")

        # Прошедшее занятие у Катюшиной (русский язык, ОГЭ) — проведено
        tutor = TutorProfile.objects.get(slug="katyushina")
        offer = TutorSubject.objects.get(tutor=tutor, level="oge")
        past_day = date.today() - timedelta(days=5)
        slot, _ = TimeSlot.objects.get_or_create(
            tutor=tutor,
            start_at=moscow(datetime.combine(past_day, time(15, 0))),
            end_at=moscow(datetime.combine(past_day, time(18, 0))),
            defaults={"status": TimeSlot.BOOKED},
        )
        completed, _ = LessonRequest.objects.get_or_create(
            student=kate, tutor_subject=offer, slot=slot,
            defaults=dict(
                duration=90, price=offer.price_90,
                lesson_start=slot.start_at,
                status=LessonRequest.COMPLETED,
            ),
        )
        Review.objects.get_or_create(
            lesson_request=completed,
            defaults=dict(
                rating=5,
                comment="Людмила Афанасьевна — супер! Наконец-то перестала бояться "
                       "сочинений, за полгода подняла оценку с 3 на 5.",
                tutor_reply="Катя, спасибо! Дальше — к 100 баллам на ОГЭ.",
            ),
        )

        # Ещё один отзыв у Лаврентьевой (школьная математика)
        tutor2 = TutorProfile.objects.get(slug="lavrentyeva")
        offer2 = TutorSubject.objects.get(tutor=tutor2)
        past_day2 = date.today() - timedelta(days=3)
        slot2, _ = TimeSlot.objects.get_or_create(
            tutor=tutor2,
            start_at=moscow(datetime.combine(past_day2, time(9, 0))),
            end_at=moscow(datetime.combine(past_day2, time(12, 0))),
            defaults={"status": TimeSlot.BOOKED},
        )
        completed2, _ = LessonRequest.objects.get_or_create(
            student=dasha, tutor_subject=offer2, slot=slot2,
            defaults=dict(
                duration=45, price=offer2.price_45,
                lesson_start=slot2.start_at,
                status=LessonRequest.COMPLETED,
            ),
        )
        Review.objects.get_or_create(
            lesson_request=completed2,
            defaults=dict(rating=4, comment="Всё понятно, спасибо! "
                           "Немного быстро для меня, но я догоняю."),
        )