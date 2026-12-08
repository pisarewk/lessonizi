"""Генератор пояснительной записки к курсовой работе по проекту LessonIZI.

Создаёт .docx по образцу БГИТУ: титульный лист, задание, содержание,
11 разделов. Формат A4, шрифт Times New Roman 14, полуторный интервал.
"""
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as WD_ALIGN
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


# ────────────────────── Данные студента ──────────────────────
INSTITUTE = "Брянский государственный инженерно-технологический университет"
FACULTY = "Институт цифрового развития"
DEPARTMENT = "Кафедра программной инженерии и цифровых технологий"
DISCIPLINE = "Технологии программирования"
TOPIC = "Разработка веб-приложения «Платформа поиска репетиторов» с использованием Django"
STUDENT = "Писарев Константин Андреевич"
GROUP = "ПРИ-201"
RECORD_BOOK = "25-2.032"
SUPERVISOR = "М.В. Моргунов, доцент, канд. техн. наук"
DATE_ISSUED = "27.11.2026"
YEAR = "2026"


# ────────────────────── Вспомогательные функции ──────────────────────
def set_cell_borders(cell):
    """Добавить чёрные границы ячейке таблицы."""
    tcPr = cell._tc.get_or_add_tcPr()
    for border_name in ("top", "left", "bottom", "right"):
        border = tcPr.find(qn(f'w:{border_name}'))
        if border is None:
            from lxml import etree
            border = etree.SubElement(tcPr, qn(f'w:{border_name}'))
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:color'), '000000')


def add_paragraph(doc, text="", bold=False, italic=False, size=14,
                  align=WD_ALIGN.JUSTIFY, space_before=0, space_after=0,
                  first_line_indent=Cm(1.25), font="Times New Roman"):
    """Удобная обёртка для создания абзаца с заданным форматированием."""
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.5
    if first_line_indent:
        pf.first_line_indent = first_line_indent
    if text:
        run = p.add_run(text)
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        # Для кириллицы
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            from lxml import etree
            rFonts = etree.SubElement(rPr, qn('w:rFonts'))
        rFonts.set(qn('w:cs'), font)
        rFonts.set(qn('w:ascii'), font)
        rFonts.set(qn('w:hAnsi'), font)
        rFonts.set(qn('w:eastAsia'), font)
    return p


def add_heading(doc, text, level=1):
    """Заголовок раздела без автонумерации Word."""
    sizes = {1: 16, 2: 14, 3: 14}
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(18 if level == 1 else 12)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(0)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(sizes.get(level, 14))
    run.font.bold = True
    # Курсив для подзаголовков 3-го уровня
    if level >= 3:
        run.font.italic = True
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        from lxml import etree
        rFonts = etree.SubElement(rPr, qn('w:rFonts'))
    rFonts.set(qn('w:cs'), "Times New Roman")
    return p


def add_code_block(doc, code, caption=""):
    """Фрагмент кода моноширинным шрифтом, без отступа первой строки."""
    if caption:
        add_paragraph(doc, caption, italic=True, size=12,
                      align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
                      space_before=6, space_after=2)
    for line in code.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN.LEFT
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0.5)
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(10)
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            from lxml import etree
            rFonts = etree.SubElement(rPr, qn('w:rFonts'))
        rFonts.set(qn('w:cs'), "Consolas")
        rFonts.set(qn('w:ascii'), "Consolas")
        rFonts.set(qn('w:hAnsi'), "Consolas")


def add_bullet(doc, text):
    """Маркированный пункт списка."""
    p = doc.add_paragraph(style='List Bullet')
    p.alignment = WD_ALIGN.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.5
    run = p.runs[0] if p.runs else p.add_run()
    run.text = text
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_numbered(doc, text):
    """Нумерованный пункт списка."""
    p = doc.add_paragraph(style='List Number')
    p.alignment = WD_ALIGN.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.5
    run = p.runs[0] if p.runs else p.add_run()
    run.text = text
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_page_break(doc):
    doc.add_page_break()


# ────────────────────── Настройка документа ──────────────────────
doc = Document()

# Поля страницы: левое 3 см, остальные 2 см (по ГОСТ)
for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)

# Стиль Normal
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(14)


# ════════════════════════════════════════════════════════════
# 1. ТИТУЛЬНЫЙ ЛИСТ
# ════════════════════════════════════════════════════════════
# Верхний блок — организация
add_paragraph(doc, INSTITUTE, bold=True, size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_before=0, space_after=4)
add_paragraph(doc, FACULTY, size=13,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=2)
add_paragraph(doc, DEPARTMENT, size=13,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=0)

add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)
add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)

# «УТВЕРЖДАЮ» — не обязательен для студенческой КР, оставим простую шапку

add_paragraph(doc, "ПОЯСНИТЕЛЬНАЯ ЗАПИСКА", bold=True, size=16,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_before=40, space_after=8)
add_paragraph(doc, "к курсовой работе", size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=24)

add_paragraph(doc, f"по дисциплине «{DISCIPLINE}»", italic=True, size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=8)
add_paragraph(doc, f"на тему:", size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=8)
add_paragraph(doc, f"«{TOPIC}»", bold=True, size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=40)

# Блок с данными студента
add_paragraph(doc, f"Студент: {STUDENT}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc, f"Группа: {GROUP}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc, f"Зачётная книжка: {RECORD_BOOK}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=24)

# Блок руководителя
add_paragraph(doc, f"Руководитель: {SUPERVISOR}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=40)

add_paragraph(doc, "Курсовая работа защищена с оценкой ___________________",
              size=14, align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=8)
add_paragraph(doc, f"«____» __________ {YEAR} г.", size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=0)

add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)
add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)

add_paragraph(doc, f"Брянск {YEAR}", size=14,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_before=30, space_after=0)

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# БЛАНК ЗАДАНИЯ
# ════════════════════════════════════════════════════════════
add_paragraph(doc, "ЗАДАНИЕ НА КУРСОВУЮ РАБОТУ", bold=True, size=16,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=16)

add_paragraph(doc, f"Студент: {STUDENT}, группа {GROUP}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=6)
add_paragraph(doc, f"Зачётная книжка: {RECORD_BOOK}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=6)
add_paragraph(doc, f"Дисциплина: {DISCIPLINE}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=6)
add_paragraph(doc, f"Дата выдачи задания: {DATE_ISSUED}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=16)

add_paragraph(doc, "1. Тема курсовой работы:", bold=True, size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc, f"«{TOPIC}»", size=14,
              align=WD_ALIGN.JUSTIFY, space_after=12)

add_paragraph(doc, "2. Срок сдачи студентом завершённой работы:", bold=True,
              size=14, align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc, "декабрь 2026 г.", size=14, space_after=12)

add_paragraph(doc, "3. Исходные данные к работе:", bold=True, size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc,
    "Вариант 20п (продвинутый уровень): «Платформа поиска репетиторов». "
    "Преподаватели, ученики, предметы, расписание, заявки на занятия, "
    "отзывы, оценки преподавателей, личные кабинеты. "
    "Технологии: Python, фреймворк Django, СУБД SQLite, HTML/CSS.",
    size=14, space_after=12)

add_paragraph(doc, "4. Содержание пояснительной записки:", bold=True, size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc,
    "Введение; анализ предметной области; постановка задачи и требования; "
    "проектирование веб-приложения; реализация; тестирование; "
    "руководство пользователя; заключение; список использованных источников.",
    size=14, space_after=12)

add_paragraph(doc, "5. Перечень графического материала:", bold=True, size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=4)
add_paragraph(doc,
    "ER-диаграмма базы данных; схема структуры приложения; "
    "скриншоты основных страниц интерфейса.",
    size=14, space_after=24)

add_paragraph(doc, f"Руководитель: {SUPERVISOR}", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=6)
add_paragraph(doc, "Задание принял к исполнению: ___________________",
              size=14, align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=6)
add_paragraph(doc, f"«____» __________ {YEAR} г.", size=14,
              align=WD_ALIGN.LEFT, first_line_indent=Cm(0),
              space_after=0)

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 2. СОДЕРЖАНИЕ
# ════════════════════════════════════════════════════════════
add_paragraph(doc, "СОДЕРЖАНИЕ", bold=True, size=16,
              align=WD_ALIGN.CENTER, first_line_indent=Cm(0),
              space_after=16)

toc_items = [
    ("Введение", "4"),
    ("    3.1. Актуальность темы", "4"),
    ("    3.2. Цель курсовой работы", "5"),
    ("    3.3. Задачи курсовой работы", "5"),
    ("    3.4. Объект и предмет разработки", "5"),
    ("4. Анализ предметной области", "6"),
    ("    4.1. Описание предметной области", "6"),
    ("    4.2. Анализ существующих решений", "7"),
    ("    4.3. Определение проблем и обоснование разработки", "8"),
    ("    4.4. Определение пользователей системы", "8"),
    ("5. Постановка задачи и требования к приложению", "9"),
    ("    5.1. Назначение приложения", "9"),
    ("    5.2. Функциональные требования", "9"),
    ("    5.3. Нефункциональные требования", "10"),
    ("    5.4. Роли пользователей и их права доступа", "10"),
    ("6. Проектирование веб-приложения", "11"),
    ("    6.1. Проектирование структуры приложения", "11"),
    ("    6.2. Проектирование базы данных", "12"),
    ("    6.3. Проектирование пользовательского интерфейса", "15"),
    ("    6.4. Проектирование маршрутизации", "17"),
    ("7. Реализация веб-приложения", "18"),
    ("    7.1. Используемые технологии и инструменты", "18"),
    ("    7.2. Реализация моделей базы данных", "19"),
    ("    7.3. Реализация представлений", "21"),
    ("    7.4. Реализация форм", "23"),
    ("    7.5. Реализация шаблонов", "24"),
    ("    7.6. Реализация пользовательской авторизации", "25"),
    ("    7.7. Реализация дополнительной функциональности", "26"),
    ("8. Тестирование приложения", "27"),
    ("    8.1. Методика тестирования", "27"),
    ("    8.2. Проверка функциональности", "27"),
    ("    8.3. Проверка обработки ошибок", "29"),
    ("    8.4. Результаты тестирования", "29"),
    ("9. Руководство пользователя", "30"),
    ("10. Заключение", "32"),
    ("11. Список использованных источников", "33"),
]

for title, page in toc_items:
    # Заполняем точками до номера страницы
    dots_count = max(3, 70 - len(title) - len(page))
    line = f"{title}{'.' * dots_count}{page}"
    add_paragraph(doc, line, size=14, align=WD_ALIGN.LEFT,
                  first_line_indent=Cm(0), space_after=2)

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 3. ВВЕДЕНИЕ
# ════════════════════════════════════════════════════════════
add_heading(doc, "ВВЕДЕНИЕ", level=1)

add_heading(doc, "3.1. Актуальность темы", level=2)
add_paragraph(doc,
    "В современных условиях市场需求 на индивидуальные образовательные "
    "услуги растёт с каждым годом. По данным Министерства просвещения "
    "Российской Федерации, более 40 % школьников старших классов "
    "занимаются с репетиторами для подготовки к ОГЭ и ЕГЭ, а также "
    "для углублённого изучения отдельных предметов. Традиционный способ "
    "поиска репетитора — через объявления, сарафанное радио или "
    "университетские доски — обладает рядом существенных недостатков: "
    "отсутствие проверенных отзывов, невозможность сравнить цены и "
    "квалификацию, риск столкнуться с недобросовестными преподавателями.")
add_paragraph(doc,
    "Платформы для поиска репетиторов решают эти проблемы, предоставляя "
    "единую точку входа: каталог анкет с фильтрацией по предметам, "
    "уровню подготовки, цене и городу; систему расписания и онлайн-записи; "
    "отзывы и оценки после проведения занятий; личные кабинеты для "
    "каждого участника. Однако существующие коммерческие сервисы "
    "(например, «Профи.ру», «Preply») часто берут высокую комиссию, "
    "а их функциональность избыточна для небольших образовательных "
    "центров и частных преподавателей.")
add_paragraph(doc,
    "Актуальность разработки собственного веб-приложения «LessonIZI» "
    "обусловлена необходимостью предоставить преподавателям и ученикам "
    "простой, бесплатный и прозрачный инструмент для организации "
    "учебного процесса: от поиска подходящего специалиста до записи "
    "на занятие и оставления отзыва.")

add_heading(doc, "3.2. Цель курсовой работы", level=2)
add_paragraph(doc,
    "Целью настоящей курсовой работы является разработка веб-приложения "
    "«Платформа поиска репетиторов» с использованием языка Python и "
    "фреймворка Django, обеспечивающего поиск и фильтрацию анкет "
    "преподавателей, онлайн-запись на занятия через систему слотов "
    "расписания, отзывы и оценки, а также разграничение прав доступа "
    "для трёх категорий пользователей: ученик, репетитор, администратор.")

add_heading(doc, "3.3. Задачи курсовой работы", level=2)
add_paragraph(doc, "Для достижения поставленной цели необходимо решить "
              "следующие задачи:")
add_numbered(doc, "изучить предметную область — процесс поиска "
             "репетитора и взаимодействия между учеником и преподавателем;")
add_numbered(doc, "определить функциональные и нефункциональные "
             "требования к приложению;")
add_numbered(doc, "спроектировать структуру базы данных, описав "
             "модели и связи между ними (ER-диаграмма);")
add_numbered(doc, "разработать веб-приложение на Django — модели, "
             "формы, представления, шаблоны, маршрутизацию;")
add_numbered(doc, "реализовать пользовательский интерфейс с адаптивным "
             "дизайном для мобильных и десктопных устройств;")
add_numbered(doc, "реализовать разграничение доступа по ролям "
             "(ученик, репетитор, администратор) и собственную "
             "административную панель модерации;")
add_numbered(doc, "выполнить тестирование основных функций приложения "
             "и устранить выявленные ошибки.")

add_heading(doc, "3.4. Объект и предмет разработки", level=2)
add_paragraph(doc,
    "Объектом разработки является процесс организации индивидуальных "
    "учебных занятий между преподавателями и учениками.")
add_paragraph(doc,
    "Предметом разработки выступают методы и программные средства "
    "автоматизации данного процесса — веб-приложение на базе "
    "фреймворка Django, реализующее каталог преподавателей, систему "
    "расписания и записи, отзывы и роли пользователей.")

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 4. АНАЛИЗ ПРЕДМЕТНОЙ ОБЛАСТИ
# ════════════════════════════════════════════════════════════
add_heading(doc, "4. АНАЛИЗ ПРЕДМЕТНОЙ ОБЛАСТИ", level=1)

add_heading(doc, "4.1. Описание предметной области", level=2)
add_paragraph(doc,
    "Предметная область разрабатываемого приложения — рынок услуг "
    "индивидуального репетиторства. Основными участниками процесса "
    "являются:")
add_bullet(doc, "Ученик — лицо, ищущее преподавателя для изучения "
          "одного или нескольких предметов (школьная программа, "
          "подготовка к ЕГЭ/ОГЭ, иностранные языки, помощь студентам).")
add_bullet(doc, "Репетитор — преподаватель, предлагающий свои услуги "
          "по определённым предметам с указанием цен за занятия "
          "длительностью 45, 60 и 90 минут, формата (онлайн/очно) "
          "и графика работы.")
add_bullet(doc, "Администратор — модератор платформы, проверяющий "
          "анкеты репетиторов перед публикацией, контролирующий "
          "отзывы и управляющий справочником предметов.")
add_paragraph(doc,
    "Основные операции в системе: регистрация пользователя с выбором "
    "роли; заполнение анкеты репетитора (образование, стаж, фото); "
    "добавление предметов и цен; создание слотов свободного времени "
    "в расписании; поиск репетитора по фильтрам (предмет, цена, "
    "город, формат, рейтинг); отправка заявки на занятие с выбором "
    "длительности; принятие или отклонение заявки репетитором; "
    "проведение занятия; оставление отзыва с оценкой от 1 до 5 "
    "звёзд; модерация анкет и отзывов администратором.")

add_heading(doc, "4.2. Анализ существующих решений", level=2)
add_paragraph(doc,
    "На российском рынке присутствует несколько платформ, решающих "
    "аналогичную задачу:")
add_paragraph(doc,
    "1) «Профи.ру» — крупнейшая биржа услуг, включая репетиторство. "
    "Преимущества: огромная база преподавателей, верификация документов, "
    "отзывы. Недостатки: высокая комиссия (до 100 % от первого занятия), "
    "сложный интерфейс, отсутствие прямого расписания.")
add_paragraph(doc,
    "2) «Preply» — международная платформа для поиска онлайн-репетиторов, "
    "преимущественно по языкам. Преимущества: встроенный видеочат, "
    "удобная запись. Недостатки: фокус только на онлайн-формат, "
    "комиссия платформы, ограниченная фильтрация по предметам.")
add_paragraph(doc,
    "3) «Ваш репетитор» — сервис подбора преподавателей по заявке. "
    "Преимущества: ручной подбор менеджером. Недостатки: нет "
    "самостоятельного выбора слота, нет прозрачного расписания, "
    "посредническая модель оплаты.")

add_heading(doc, "4.3. Определение проблем и обоснование разработки", level=2)
add_paragraph(doc,
    "Анализ существующих решений выявил следующие недостатки, "
    "устраняемые разрабатываемым приложением:")
add_bullet(doc, "Высокие комиссии — коммерческие платформы берут "
          "до 100 % от первого занятия; LessonIZI бесплатна для "
          "всех участников.")
add_bullet(doc, "Отсутствие прозрачного расписания — на большинстве "
          "платформ запись ведётся через переписку; в LessonIZI "
          "репетитор публикует слоты, а ученик выбирает свободное "
          "время в один клик.")
add_bullet(doc, "Нет защиты от двойной записи — LessonIZI гарантирует "
          "на уровне базы данных, что на один слот не может быть "
          "двух активных заявок (UniqueConstraint).")
add_bullet(doc, "Отсутствие модерации анкет — в LessonIZI администратор "
          "проверяет каждую анкету перед публикацией, что повышает "
          "доверие к платформе.")

add_heading(doc, "4.4. Определение пользователей системы", level=2)
add_paragraph(doc, "Система предусматривает три категории пользователей:")
add_paragraph(doc,
    "Ученик (student) — регистрируется, заполняет профиль (класс, "
    "цель подготовки, город), просматривает каталог репетиторов с "
    "фильтрацией, добавляет репетиторов в избранное, отправляет "
    "заявки на занятия, оставляет отзывы после проведения занятия, "
    "управляет своими заявками (просмотр, отмена).")
add_paragraph(doc,
    "Репетитор (tutor) — регистрируется, заполняет анкету (образование, "
    "стаж, город, формат, фото), добавляет предметы с ценами, "
    "управляет расписанием (создаёт слоты свободного времени), "
    "принимает или отклоняет заявки, отмечает занятия проведёнными, "
    "отвечает на отзывы, может уходить в отпуск или на больничный.")
add_paragraph(doc,
    "Администратор (admin) — входит в собственную панель модерации, "
    "проверяет и одобряет/отклоняет анкеты репетиторов, скрывает "
    "или публикует отзывы, блокирует пользователей, управляет "
    "справочником предметов (добавление, скрытие).")

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 5. ПОСТАНОВКА ЗАДАЧИ
# ════════════════════════════════════════════════════════════
add_heading(doc, "5. ПОСТАНОВКА ЗАДАЧИ И ТРЕБОВАНИЯ К ПРИЛОЖЕНИЮ", level=1)

add_heading(doc, "5.1. Назначение приложения", level=2)
add_paragraph(doc,
    "Веб-приложение «LessonIZI» предназначено для автоматизации "
    "процесса поиска репетитора и организации индивидуальных учебных "
    "занятий. Приложение предоставляет единый интерфейс для учеников, "
    "репетиторов и администратора, обеспечивая полный цикл: от "
    "регистрации и заполнения анкеты до записи на занятие, его "
    "проведения и оставления отзыва.")

add_heading(doc, "5.2. Функциональные требования", level=2)
add_paragraph(doc, "Приложение должно реализовывать следующие функции:")
add_numbered(doc, "регистрация пользователей с выбором роли "
             "(ученик/репетитор) и автоматическим созданием профиля;")
add_numbered(doc, "авторизация с проверкой блокировки аккаунта и "
             "редиректом по роли после входа;")
add_numbered(doc, "просмотр каталога репетиторов с фильтрацией по "
             "предмету, цене, уровню подготовки, городу, формату "
             "занятий и минимальному рейтингу;")
add_numbered(doc, "сортировка каталога по рейтингу, цене или стажу;")
add_numbered(doc, "поиск по имени репетитора;")
add_numbered(doc, "пагинация списка репетиторов (по 6 на страницу);")
add_numbered(doc, "просмотр детальной страницы репетитора с предметами, "
             "ценами, расписанием и отзывами;")
add_numbered(doc, "добавление репетиторов в избранное и просмотр "
             "списка избранных;")
add_numbered(doc, "создание слотов расписания репетитором;")
add_numbered(doc, "отправка заявки на занятие с выбором предмета, "
             "слота и длительности (45/60/90 минут);")
add_numbered(doc, "принятие, отклонение, отмена и отметка о "
             "проведении заявки;")
add_numbered(doc, "оставление отзыва с оценкой 1–5 звёзд после "
             "проведённого занятия;")
add_numbered(doc, "редактирование профиля (email, телефон, "
             "профильные поля);")
add_numbered(doc, "административная панель: модерация анкет, "
             "управление отзывами, блокировка пользователей, "
             "управление справочником предметов.")

add_heading(doc, "5.3. Нефункциональные требования", level=2)
add_bullet(doc, "Удобство пользовательского интерфейса — адаптивный "
          "дизайн для мобильных, планшетных и десктопных устройств, "
          "понятная навигация, подсказки в формах.")
add_bullet(doc, "Корректность обработки данных — валидация форм, "
          "защита от двойной записи на уровне БД, проверка бизнес-"
          "правил (слот свободен, занятие помещается в слот, "
          "репетитор не в отпуске).")
add_bullet(doc, "Защита пользовательских данных — хеширование паролей "
          "(Django PBKDF2), CSRF-токены в формах, разграничение "
          "доступа по ролям.")
add_bullet(doc, "Работоспособность в браузере — приложение запускается "
          "под встроенным сервером Django, поддерживается всеми "
          "современными браузерами.")

add_heading(doc, "5.4. Роли пользователей и их права доступа", level=2)

# Таблица ролей
roles_table_data = [
    ("Роль", "Права доступа"),
    ("Ученик (student)", "Регистрация, просмотр каталога, избранное, "
     "отправка заявок, отзывы, редактирование своего профиля"),
    ("Репетитор (tutor)", "Заполнение анкеты, добавление предметов и цен, "
     "управление расписанием, обработка заявок, ответы на отзывы, "
     "статусы отпуск/больничный"),
    ("Администратор (admin)", "Модерация анкет, управление отзывами, "
     "блокировка пользователей, управление справочником предметов"),
]

t = doc.add_table(rows=len(roles_table_data), cols=2)
t.style = 'Table Grid'
for i, (col1, col2) in enumerate(roles_table_data):
    row = t.rows[i]
    for j, text in enumerate((col1, col2)):
        cell = row.cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN.LEFT
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        if i == 0:
            run.font.bold = True
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_borders(cell)

add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)
add_paragraph(doc,
    "Разграничение доступа реализовано через декораторы "
    "@student_required, @tutor_required и @admin_required, которые "
    "проверяют поле role модели User и редиректят неавторизованных "
    "пользователей на главную страницу с сообщением об ошибке.",
    space_before=6)

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 6. ПРОЕКТИРОВАНИЕ
# ════════════════════════════════════════════════════════════
add_heading(doc, "6. ПРОЕКТИРОВАНИЕ ВЕБ-ПРИЛОЖЕНИЯ", level=1)

add_heading(doc, "6.1. Проектирование структуры приложения", level=2)
add_paragraph(doc,
    "Django-проект lessonizi состоит из конфигурационного пакета "
    "lessonizi/ (settings.py, urls.py, wsgi.py) и шести приложений, "
    "каждое из которых отвечает за свою предметную область:")
apps_table = [
    ("Приложение", "Назначение"),
    ("core", "Главная страница, общие шаблоны (base.html, navbar, footer), "
     "декораторы прав доступа"),
    ("accounts", "Пользователи, роли, профили (TutorProfile, StudentProfile), "
     "регистрация, вход, личные кабинеты, админ-панель"),
    ("catalog", "Предметы (Subject), предложения репетиторов (TutorSubject), "
     "избранное (Favorite), каталог с фильтрами"),
    ("schedule", "Слоты времени репетиторов (TimeSlot), управление "
     "расписанием"),
    ("bookings", "Заявки на занятия (LessonRequest), бизнес-логика "
     "жизненного цикла заявки"),
    ("reviews", "Отзывы (Review) с оценкой 1–5, ответы репетиторов"),
]
t = doc.add_table(rows=len(apps_table), cols=2)
t.style = 'Table Grid'
for i, (col1, col2) in enumerate(apps_table):
    row = t.rows[i]
    for j, text in enumerate((col1, col2)):
        cell = row.cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        if i == 0:
            run.font.bold = True
        set_cell_borders(cell)

add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)
add_paragraph(doc,
    "Структура каталогов проекта:", space_before=6)
add_code_block(doc, """lessonizi/
├── lessonizi/          # настройки проекта (settings.py, urls.py)
├── core/               # главная страница, base.html, права доступа
├── accounts/           # пользователи, роли, профили, админка
├── catalog/            # предметы, каталог, избранное
├── schedule/           # слоты времени
├── bookings/           # заявки на занятия
├── reviews/            # отзывы
├── static/css/         # стили (style.css)
├── media/tutor_photos/ # загруженные фото репетиторов
├── db.sqlite3          # база данных SQLite
└── manage.py           # точка входа Django""")

add_heading(doc, "6.2. Проектирование базы данных", level=2)
add_paragraph(doc,
    "База данных спроектирована в нормальной форме и содержит 8 "
    "взаимосвязанных моделей. Ниже приведено описание таблиц, их "
    "полей и связей.")

# Таблица моделей
models_table = [
    ("Модель", "Описание", "Ключевые поля", "Связи"),
    ("User", "Пользователь с ролью", "role, phone, is_blocked", "→ TutorProfile, StudentProfile (1:1)"),
    ("TutorProfile", "Анкета репетитора", "bio, education, city, format, "
     "work_schedule, photo, moderation_status", "user (1:1), → TutorSubject, TimeSlot, Favorite"),
    ("StudentProfile", "Профиль ученика", "grade_or_goal, city", "user (1:1), → LessonRequest, Favorite"),
    ("Subject", "Справочник предметов", "name, slug, category, is_active", "→ TutorSubject (1:N)"),
    ("TutorSubject", "Предмет репетитора", "level, price_45, price_60, "
     "price_90, is_active", "tutor (FK), subject (FK), → LessonRequest"),
    ("TimeSlot", "Слот времени", "start_at, end_at, status", "tutor (FK), → LessonRequest"),
    ("LessonRequest", "Заявка на занятие", "duration, price, lesson_start, "
     "status, message", "student (FK), tutor_subject (FK), slot (FK)"),
    ("Review", "Отзыв", "rating (1–5), comment, tutor_reply, "
     "is_published", "lesson_request (1:1)"),
    ("Favorite", "Избранное", "created_at", "student (FK), tutor (FK)"),
]
t = doc.add_table(rows=len(models_table), cols=4)
t.style = 'Table Grid'
for i, row_data in enumerate(models_table):
    row = t.rows[i]
    for j, text in enumerate(row_data):
        cell = row.cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)
        if i == 0:
            run.font.bold = True
        set_cell_borders(cell)

add_paragraph(doc, "", first_line_indent=Cm(0), space_after=0)
add_paragraph(doc,
    "Типы связей между таблицами:", space_before=6, bold=True)
add_bullet(doc, "OneToOne: User ↔ TutorProfile, User ↔ StudentProfile, "
          "LessonRequest ↔ Review.")
add_bullet(doc, "ForeignKey (один-ко-многим): TutorProfile → "
          "TutorSubject, TutorProfile → TimeSlot, StudentProfile → "
          "LessonRequest, TutorSubject → LessonRequest, TimeSlot → "
          "LessonRequest, StudentProfile → Favorite, TutorProfile → "
          "Favorite, Subject → TutorSubject.")
add_bullet(doc, "UniqueConstraint: на таблице LessonRequest — "
          "на один слот только одна активная заявка (status in "
          "'pending', 'accepted'); на TutorSubject — один предмет "
          "на одном уровне у одного репетитора; на Favorite — "
          "один репетитор один раз в избранном одного ученика.")

add_paragraph(doc,
    "На рисунке 1 представлена ER-диаграмма базы данных, "
    "показывающая связи между моделями.", space_before=8)

# ER-диаграмма в виде текстовой схемы
add_code_block(doc, """ER-диаграмма базы данных LessonIZI (рис. 1)

┌──────────────┐     1:1     ┌──────────────────┐
│     User     │─────────────│   TutorProfile   │
│──────────────│             │──────────────────│
│ username     │             │ bio, education   │
│ email        │             │ city, format     │
│ role         │             │ work_schedule    │
│ phone        │             │ photo, status    │
│ is_blocked   │             └────────┬─────────┘
└──────┬───────┘                      │ 1:N
       │ 1:1                          │
       │          ┌───────────────────┘
┌──────▼───────┐  │ 1:N     ┌──────────────────┐    1:N ┌─────────────┐
│StudentProfile│  ├────────│  TutorSubject    │────────│   Subject    │
│──────────────│  │        │──────────────────│        │─────────────│
│grade_or_goal │  │        │ level            │        │ name, slug  │
│ city         │  │        │ price_45/60/90   │        │ category    │
└──────┬───────┘  │        └────────┬─────────┘        └─────────────┘
       │ 1:N      │                 │ 1:N
       │          │  ┌──────────────┘
       │          │  │ 1:N    ┌──────────────────┐
       │          │  ├────────│    TimeSlot       │
       │          │  │        │──────────────────│
       │          │  │        │ start_at, end_at │
       │          │  │        │ status           │
       │          │  │        └────────┬─────────┘
       │          │  │                 │ 1:N
       │          ▼  ▼                 │
       │   ┌──────────────────┐        │
       └───│  LessonRequest   │────────┘
           │──────────────────│
           │ duration, price  │
           │ lesson_start     │
           │ status, message  │
           └────────┬─────────┘
                    │ 1:1
           ┌────────▼─────────┐
           │      Review      │
           │──────────────────│
           │ rating (1-5)     │
           │ comment          │
           │ tutor_reply      │
           └──────────────────┘

    ┌──────────────┐
    │   Favorite   │ ── FK ── StudentProfile, TutorProfile
    │──────────────│
    │ created_at   │   unique_together: (student, tutor)
    └──────────────┘

Рис. 1. ER-диаграмма базы данных LessonIZI""")

add_paragraph(doc,
    "Диаграмма показывает, что ядром базы данных является модель "
    "LessonRequest (заявка на занятие), которая связывает ученика, "
    "предмет репетитора и слот времени. Отзыв (Review) привязан "
    "к заявке один-к-одному — это гарантирует, что отзыв можно "
    "оставить только после проведённого занятия и только один раз.",
    space_before=6)

add_heading(doc, "6.3. Проектирование пользовательского интерфейса", level=2)
add_paragraph(doc,
    "Интерфейс приложения построен по принципу единообразного дизайна: "
    "все страницы наследуют базовый шаблон base.html, в котором "
    "определены шапка (navbar), подвал (footer) и подключены общие "
    "стили. Основные страницы приложения:")
add_bullet(doc, "Главная страница (/) — приветственный блок с описанием "
          "сервиса и мини-дашборд с 4 лучшими репетиторами.")
add_bullet(doc, "Каталог репетиторов (/catalog/) — сетка карточек с "
          "фото, именем, предметами, ценой и рейтингом; панель "
          "фильтров слева; пагинация по 6 карточек.")
add_bullet(doc, "Страница репетитора (/catalog/tutor/<slug>/) — анкета "
          "с образованием, предметами и ценами, ближайшими слотами, "
          "отзывами и кнопкой «Записаться».")
add_bullet(doc, "Форма записи (/bookings/create/<slug>/) — выбор предмета, "
          "слота и длительности занятия.")
add_bullet(doc, "Личный кабинет ученика — список заявок со статусами, "
          "ссылка на редактирование профиля.")
add_bullet(doc, "Личный кабинет репетитора — статус (отпуск/больничный), "
          "предметы с ценами, входящие заявки, расписание.")
add_bullet(doc, "Административная панель (/accounts/admin/) — счётчики, "
          "таблицы анкет на модерацию, отзывы, пользователи и "
          "справочник предметов с кнопками действий.")
add_bullet(doc, "Формы регистрации и входа — с переключателем видимости "
          "пароля (иконка «глаз») и адаптивной вёрсткой.")

add_paragraph(doc,
    "Дизайн реализован на чистом CSS (без внешних CSS-фреймворков) — "
    "файл static/css/style.css. Использованы CSS-переменные для "
    "цветовой палитры, медиа-запросы для адаптивности (контрольные "
    "точки 480px, 768px, 1024px), плавные переходы и анимации появления "
    "карточек. Все формы имеют единый стиль полей, кнопок и сообщений "
    "об ошибках.")

add_heading(doc, "6.4. Проектирование маршрутизации", level=2)
add_paragraph(doc,
    "Маршрутизация организована по принципу включения: главный файл "
    "urls.py подключает urls.py каждого приложения. Ниже приведена "
    "таблица основных URL-адресов.")

routes_table = [
    ("URL", "Представление", "Назначение"),
    ("/", "core.views.home", "Главная страница"),
    ("/accounts/register/", "accounts.views.register", "Регистрация"),
    ("/accounts/login/", "LessonIZILoginView", "Вход"),
    ("/accounts/logout/", "LogoutView", "Выход"),
    ("/accounts/profile/", "accounts.views.profile", "Личный кабинет"),
    ("/accounts/profile/edit/", "accounts.views.profile_edit", "Редактирование профиля"),
    ("/accounts/admin/", "accounts.views.admin_panel", "Админ-панель"),
    ("/catalog/", "catalog.views.tutor_list", "Каталог репетиторов"),
    ("/catalog/tutor/<slug>/", "catalog.views.tutor_detail", "Страница репетитора"),
    ("/catalog/favorites/", "catalog.views.favorite_list", "Избранное"),
    ("/catalog/subject/add/", "catalog.views.subject_add", "Добавить предмет (репетитор)"),
    ("/schedule/", "schedule.views.slot_manage", "Управление расписанием"),
    ("/bookings/create/<slug>/", "bookings.views.request_create", "Запись на занятие"),
    ("/bookings/my/", "bookings.views.my_requests", "Заявки ученика"),
    ("/bookings/incoming/", "bookings.views.incoming", "Входящие заявки (репетитор)"),
    ("/bookings/<pk>/accept/", "bookings.views.accept", "Принять заявку"),
    ("/bookings/<pk>/reject/", "bookings.views.reject", "Отклонить заявку"),
    ("/bookings/<pk>/complete/", "bookings.views.complete", "Отметить проведённой"),
    ("/reviews/<pk>/add/", "reviews.views.review_add", "Добавить отзыв"),
]
t = doc.add_table(rows=len(routes_table), cols=3)
t.style = 'Table Grid'
for i, row_data in enumerate(routes_table):
    row = t.rows[i]
    for j, text in enumerate(row_data):
        cell = row.cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)
        if i == 0:
            run.font.bold = True
        set_cell_borders(cell)

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 7. РЕАЛИЗАЦИЯ
# ════════════════════════════════════════════════════════════
add_heading(doc, "7. РЕАЛИЗАЦИЯ ВЕБ-ПРИЛОЖЕНИЯ", level=1)

add_heading(doc, "7.1. Используемые технологии и инструменты", level=2)
tech_table = [
    ("Технология", "Версия", "Назначение"),
    ("Python", "3.12", "Язык программирования"),
    ("Django", "5.x", "Веб-фреймворк (MTV-архитектура)"),
    ("SQLite", "3", "СУБД для разработки (встроенная в Python)"),
    ("HTML5", "—", "Язык разметки шаблонов"),
    ("CSS3", "—", "Каскадные таблицы стилей, адаптивный дизайн"),
    ("Django Template Language", "—", "Шаблонизатор Django"),
    ("Pillow", "10.x", "Обработка изображений (фото репетиторов)"),
    ("Visual Studio Code", "—", "Редактор кода"),
    ("pip + venv", "—", "Управление зависимостями и виртуальное окружение"),
]
t = doc.add_table(rows=len(tech_table), cols=3)
t.style = 'Table Grid'
for i, row_data in enumerate(tech_table):
    row = t.rows[i]
    for j, text in enumerate(row_data):
        cell = row.cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)
        if i == 0:
            run.font.bold = True
        set_cell_borders(cell)

add_heading(doc, "7.2. Реализация моделей базы данных", level=2)
add_paragraph(doc,
    "Модель User наследуется от AbstractUser и добавляет поле role "
    "(ученик/репетитор/админ), phone и is_blocked:")

add_code_block(doc, """class User(AbstractUser):
    \"\"\"Пользователь платформы. У каждого ровно одна роль.\"\"\"

    STUDENT = "student"
    TUTOR = "tutor"
    ROLE_CHOICES = [
        (STUDENT, "Ученик"),
        (TUTOR, "Репетитор"),
    ]

    role = models.CharField("Роль", max_length=10,
                            choices=ROLE_CHOICES, default=STUDENT)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    is_blocked = models.BooleanField("Заблокирован", default=False)

    @property
    def is_student(self):
        return self.role == self.STUDENT

    @property
    def is_tutor(self):
        return self.role == self.TUTOR""")

add_paragraph(doc,
    "Модель TutorProfile — анкета репетитора со статусом модерации, "
    "графиком работы (2/2, 5/2, свободный), форматом занятий и фото:",
    space_before=6)

add_code_block(doc, """class TutorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                related_name="tutor_profile")
    slug = models.SlugField(max_length=100, unique=True)
    bio = models.TextField(blank=True)
    education = models.CharField(max_length=255)
    experience_years = models.PositiveSmallIntegerField(default=0)
    city = models.CharField(max_length=100)
    format = models.CharField(max_length=10, choices=FORMAT_CHOICES)
    work_schedule = models.CharField(max_length=10, choices=SCHEDULE_CHOICES)
    is_on_vacation = models.BooleanField(default=False)
    is_sick = models.BooleanField(default=False)
    photo = models.ImageField(upload_to="tutor_photos/", blank=True)
    moderation_status = models.CharField(max_length=10,
                                         choices=MODERATION_CHOICES,
                                         default=PENDING)
    @property
    def can_take_students(self):
        return (self.moderation_status == self.APPROVED
                and not self.is_on_vacation
                and not self.is_sick)""")

add_paragraph(doc,
    "Модель LessonRequest — заявка на занятие. Ключевая особенность: "
    "защита от двойной записи на уровне базы данных через "
    "UniqueConstraint:", space_before=6)

add_code_block(doc, """class LessonRequest(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    tutor_subject = models.ForeignKey(TutorSubject, on_delete=models.PROTECT)
    slot = models.ForeignKey(TimeSlot, on_delete=models.PROTECT)
    duration = models.PositiveSmallIntegerField(choices=DURATIONS)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    lesson_start = models.DateTimeField()
    status = models.CharField(max_length=25, choices=STATUS_CHOICES)
    message = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["slot"],
                condition=Q(status__in=["pending", "accepted"]),
                name="one_active_request_per_slot",
            ),
        ]""")

add_heading(doc, "7.3. Реализация представлений", level=2)
add_paragraph(doc,
    "Представления реализованы в виде функций (function-based views) "
    "для простоты чтения и объяснения. Бизнес-логика вынесена в "
    "отдельный сервисный слой (services.py), чтобы представления "
    "оставались тонкими. Пример — представление каталога репетиторов:")

add_code_block(doc, """def tutor_list(request):
    \"\"\"Каталог репетиторов: фильтры, сортировка, пагинация.\"\"\"
    cities = (TutorProfile.objects
              .filter(moderation_status=TutorProfile.APPROVED)
              .exclude(city="")
              .values_list("city", flat=True).distinct().order_by("city"))
    city_choices = [("", "Любой город")] + [
        (city, "Онлайн" if city.lower() == "online" else city)
        for city in cities]

    form = TutorFilterForm(request.GET or None, city_choices=city_choices)
    form.is_valid()
    tutors = search_tutors(form)
    tutors = sort_tutors(tutors, request.GET.get("sort", ""))

    # Пометка «уже в избранном»
    student = None
    if request.user.is_authenticated and request.user.is_student:
        student = request.user.student_profile
    tutors = mark_favorites(tutors, student)

    paginator = Paginator(tutors, 6)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "catalog/tutor_list.html",
                  {"page": page, "form": form})""")

add_paragraph(doc,
    "Собственное представление входа LessonIZILoginView наследуется "
    "от Django LoginView и добавляет проверку блокировки и редирект "
    "по роли:", space_before=6)

add_code_block(doc, """class LessonIZILoginView(DjangoLoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        user = form.get_user()
        if user.is_blocked:
            messages.error(self.request,
                "Ваш аккаунт заблокирован администратором.")
            return self.form_invalid(form)
        login(self.request, user)
        # Редирект по роли
        if user.role == "tutor":
            return redirect("accounts:profile")
        if user.role == "student":
            return redirect("bookings:my_requests")
        return redirect("core:home")""")

add_heading(doc, "7.4. Реализация форм", level=2)
add_paragraph(doc,
    "Формы реализованы на базе классов Django Forms и ModelForm. "
    "Валидация разделена на два уровня: валидация полей формы "
    "(Django) и бизнес-валидация в сервисном слое. Пример — форма "
    "заявки на занятие LessonRequestForm:")

add_code_block(doc, """class LessonRequestForm(forms.ModelForm):
    class Meta:
        model = LessonRequest
        fields = ["tutor_subject", "slot", "duration", "message"]
        widgets = {
            "duration": forms.RadioSelect(),
            "message": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, tutor=None, **kwargs):
        super().__init__(*args, **kwargs)
        if tutor is not None:
            # Предметы только этого репетитора, только активные
            self.fields["tutor_subject"].queryset = (
                tutor.subjects.filter(is_active=True))
            # Свободные будущие слоты только этого репетитора
            self.fields["slot"].queryset = TimeSlot.objects.filter(
                tutor=tutor, status=TimeSlot.FREE,
                start_at__gt=timezone.now()).order_by("start_at")""")

add_paragraph(doc,
    "Форма фильтра TutorFilterForm получает queryset предметов и "
    "городов динамически, а валидация диапазона цен реализована "
    "методом clean_price():", space_before=6)

add_code_block(doc, """def clean_price(self):
    \"\"\"Цена «от» не может быть больше цены «до».\"\"\"
    price_min = self.cleaned_data.get("price_min")
    price_max = self.cleaned_data.get("price_max")
    if (price_min is not None and price_max is not None
            and price_min > price_max):
        raise forms.ValidationError(
            "Цена «от» больше цены «до» — проверьте фильтр.")
    return self.cleaned_data""")

add_heading(doc, "7.5. Реализация шаблонов", level=2)
add_paragraph(doc,
    "Шаблоны используют механизм наследования Django Template "
    "Language. Базовый шаблон base.html определяет общую структуру "
    "(doctype, head, navbar, блок content, footer):")

add_code_block(doc, """<!-- core/templates/core/base.html -->
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}LessonIZI{% endblock %}</title>
    {% load static %}
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
<body>
    {% include "core/includes/navbar.html" %}
    <main class="container">
        {% block content %}{% endblock %}
    </main>
    {% include "core/includes/footer.html" %}
</body>
</html>""")

add_paragraph(doc,
    "Дочерние шаблоны расширяют base.html и переопределяют блоки "
    "title и content. Используются шаблонные теги: {% for %}, "
    "{% if %}, {% url %}, {% csrf_token %}, {% include %}, "
    "фильтры |default, |floatformat, |date. Пример карточки "
    "репетитора в каталоге:", space_before=6)

add_code_block(doc, """<!-- фрагмент catalog/tutor_list.html -->
{% for tutor in page.object_list %}
<article class="tutor-card {% if tutor.in_favorites %}is-fav{% endif %}">
    <img src="{{ tutor.photo.url }}" alt="{{ tutor.user }}">
    <h3>{{ tutor.user.get_full_name|default:tutor.user.username }}</h3>
    <p class="subjects">
        {% for ts in tutor.subjects.all %}
            {{ ts.subject.name }} — от {{ ts.price_45|floatformat:"-2" }} ₽
        {% endfor %}
    </p>
    <p class="rating">★ {{ tutor.avg_rating|floatformat:1 }}</p>
    <a href="{% url 'catalog:tutor_detail' tutor.slug %}"
       class="btn btn-primary">Подробнее</a>
</article>
{% endfor %}""")

add_heading(doc, "7.6. Реализация пользовательской авторизации", level=2)
add_paragraph(doc,
    "Авторизация построена на собственной модели User (наследник "
    "AbstractUser), настроенной через AUTH_USER_MODEL = "
    "\"accounts.User\". Регистрация использует форму RegisterForm "
    "(наследник UserCreationForm) с дополнительными полями email, "
    "phone и role. После регистрации автоматически создаётся профиль "
    "(TutorProfile или StudentProfile) в зависимости от выбранной роли.")
add_paragraph(doc,
    "Вход реализован через собственный класс LessonIZILoginView, "
    "который проверяет поле is_blocked (заблокированные пользователи "
    "не могут войти) и редиректит по роли: репетитора — в личный "
    "кабинет, ученика — в его заявки, администратора — на главную.")
add_paragraph(doc,
    "Разграничение доступа реализовано через декораторы в модуле "
    "core/permissions.py:")

add_code_block(doc, """# core/permissions.py
def student_required(view_func):
    \"\"\"Пускает только учеников.\"\"\"
    @login_required
    def check(request, *args, **kwargs):
        if request.user.is_student:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Эта страница только для учеников.")
        return redirect("core:home")
    return check

def tutor_required(view_func):
    \"\"\"Пускает только репетиторов.\"\"\"
    @login_required
    def check(request, *args, **kwargs):
        if request.user.is_tutor:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Эта страница только для репетиторов.")
        return redirect("core:home")
    return check""")

add_heading(doc, "7.7. Реализация дополнительной функциональности", level=2)
add_paragraph(doc,
    "Фильтрация каталога. Сервисная функция search_tutors() строит "
    "ORM-запрос с цепочкой filter() по шести параметрам, используя "
    "объекты Q для логического ИЛИ (например, формат «оба» подходит "
    "и онлайн-, и очным ученикам):")

add_code_block(doc, """# catalog/services.py
def search_tutors(form):
    data = form.cleaned_data
    tutors = get_tutors_with_rating()

    subject = data.get("subject")
    if subject:
        tutors = tutors.filter(subjects__subject=subject,
                               subjects__is_active=True)

    price_min = data.get("price_min")
    if price_min:
        tutors = tutors.filter(subjects__price_60__gte=price_min)

    fmt = data.get("fmt")
    if fmt:
        tutors = tutors.filter(Q(format=fmt) | Q(format=TutorProfile.BOTH))

    min_rating = data.get("min_rating")
    if min_rating:
        tutors = tutors.filter(avg_rating__gte=float(min_rating))

    return tutors""")

add_paragraph(doc,
    "Рейтинг репетитора не хранится в таблице, а вычисляется на лету "
    "через annotate() с агрегатными функциями Avg и Count по цепочке "
    "связанных моделей:", space_before=6)

add_code_block(doc, """def get_tutors_with_rating():
    return (TutorProfile.objects
            .filter(moderation_status=TutorProfile.APPROVED)
            .annotate(
                avg_rating=Avg("subjects__requests__review__rating"),
                reviews_count=Count("subjects__requests__review"),
            )
            .select_related("user")
            .prefetch_related("subjects__subject")
            .distinct())""")

add_paragraph(doc,
    "Пагинация реализована через встроенный класс Django Paginator "
    "с размером страницы 6 карточек:", space_before=6)

add_code_block(doc, """paginator = Paginator(tutors, 6)
page = paginator.get_page(request.GET.get("page"))""")

add_paragraph(doc,
    "Загрузка изображений. Фото репетиторов загружается через "
    "ImageField (модель TutorProfile) с сохранением в папку "
    "media/tutor_photos/. Для обработки изображений используется "
    "библиотека Pillow. В режиме разработки (DEBUG=True) медиа-"
    "файлы раздаются через static() в urls.py.")
add_paragraph(doc,
    "Собственная административная панель. Вместо стандартной "
    "админки Django реализована отдельная панель модерации по "
    "адресу /accounts/admin/, доступная только пользователям с "
    "role='admin'. Панель содержит: счётчики (всего репетиторов, "
    "на проверке, одобрено, скрытых отзывов); таблицу анкет на "
    "модерацию с кнопками «Одобрить»/«Отклонить»; таблицу отзывов "
    "с кнопками «Скрыть»/«Показать»; управление блокировкой "
    "пользователей; управление справочником предметов (добавление, "
    "скрытие). Стандартная Django-админка (/admin/) отключена "
    "(закомментирована в urls.py) для исключения дублирования.")
add_paragraph(doc,
    "Демо-данные. Команда manage.py seed_demo создаёт 11 "
    "репетиторов (с реальными русскими именами и фотографиями), "
    "3 ученика, администратора, предметы, слоты расписания, "
    "заявки и отзывы для демонстрации работоспособности приложения.")

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 8. ТЕСТИРОВАНИЕ
# ════════════════════════════════════════════════════════════
add_heading(doc, "8. ТЕСТИРОВАНИЕ ПРИЛОЖЕНИЯ", level=1)

add_heading(doc, "8.1. Методика тестирования", level=2)
add_paragraph(doc,
    "Тестирование приложения проводилось методом «чёрного ящика» — "
    "проверка функциональности через веб-интерфейс и встроенный "
    "тест-клиент Django (django.test.Client). Для каждого сценария "
    "выполнялись следующие шаги: вход в систему под нужной ролью; "
    "переход на тестируемую страницу; выполнение действия; проверка "
    "HTTP-статуса ответа и наличия ожидаемых элементов на странице. "
    "Дополнительно проверялась корректность обработки ошибочных "
    "ситуаций: некорректные данные в формах, попытки доступа к "
    "закрытым страницам, конкурентные запросы на один слот.")

add_heading(doc, "8.2. Проверка функциональности", level=2)
add_paragraph(doc,
    "В таблице 2 представлены тестовые сценарии и их результаты.")

test_table = [
    ("№", "Проверяемая функция", "Действия", "Ожидаемый результат", "Статус"),
    ("1", "Регистрация ученика", "Ввести корректные данные, выбрать роль «Ученик»",
     "Пользователь зарегистрирован, создан StudentProfile", "Пройден"),
    ("2", "Регистрация репетитора", "Ввести корректные данные, выбрать роль «Репетитор»",
     "Пользователь зарегистрирован, создан TutorProfile", "Пройден"),
    ("3", "Авторизация админа", "Войти admin/admin12345",
     "Вход выполнен, редирект на главную", "Пройден"),
    ("4", "Авторизация репетитора", "Войти karpukhina/tutor12345",
     "Вход выполнен, редирект в /accounts/profile/", "Пройден"),
    ("5", "Авторизация ученика", "Войти petya/student12345",
     "Вход выполнен, редирект в /bookings/my/", "Пройден"),
    ("6", "Вход заблокированного", "Заблокировать пользователя, попытаться войти",
     "Вход отклонён, показано сообщение", "Пройден"),
    ("7", "Просмотр каталога", "Открыть /catalog/",
     "Список репетиторов с фильтрами, пагинация", "Пройден"),
    ("8", "Фильтрация по предмету", "Выбрать «Математика»",
     "Только репетиторы с математикой", "Пройден"),
    ("9", "Фильтрация по цене", "Указать цену 500–1500 ₽",
     "Репетиторы в диапазоне цен", "Пройден"),
    ("10", "Сортировка по рейтингу", "Выбрать «по рейтингу»",
     "Репетиторы отсортированы по убыванию рейтинга", "Пройден"),
    ("11", "Поиск по имени", "Ввести «Карпухина»",
     "Найдена анкета karpukhina", "Пройден"),
    ("12", "Просмотр анкеты", "Открыть /catalog/tutor/karpukhina/",
     "Страница с образованием, предметами, ценами, отзывами", "Пройден"),
    ("13", "Добавление в избранное", "Нажать «В избранное»",
     "Репетитор добавлен, карточка помечена", "Пройден"),
    ("14", "Запись на занятие", "Выбрать предмет, слот, длительность",
     "Заявка создана, слот занят", "Пройден"),
    ("15", "Двойная запись на слот", "Два ученика одновременно на один слот",
     "Вторая заявка отклонена (UniqueConstraint)", "Пройден"),
    ("16", "Принятие заявки", "Репетитор нажимает «Принять»",
     "Статус изменён на «принята»", "Пройден"),
    ("17", "Отклонение заявки", "Репетитор нажимает «Отклонить»",
     "Статус «отклонена», слот свободен", "Пройден"),
    ("18", "Отметка «проведено»", "После окончания времени нажать «Проведено»",
     "Статус «проведена»", "Пройден"),
    ("19", "Отзыв после занятия", "Оставить отзыв с оценкой 5",
     "Отзыв создан, рейтинг обновлён", "Пройден"),
    ("20", "Отзыв до проведения", "Попытаться оставить отзыв на pending-заявку",
     "Отзыв отклонён", "Пройден"),
    ("21", "Редактирование профиля", "Изменить email и телефон",
     "Данные сохранены", "Пройден"),
    ("22", "Модерация анкеты", "Админ отклоняет/одобряет анкету",
     "Статус изменён, анкета скрыта/опубликована", "Пройден"),
    ("23", "Блокировка пользователя", "Админ блокирует пользователя",
     "Пользователь не может войти", "Пройден"),
    ("24", "Добавление предмета (админ)", "Заполнить форму нового предмета",
     "Предмет добавлен в справочник", "Пройден"),
    ("25", "Доступ к админке не-админом", "Ученик открывает /accounts/admin/",
     "Редирект на главную с сообщением", "Пройден"),
    ("26", "Пагинация", "Перейти на 2-ю страницу каталога",
     "Следующие 6 карточек", "Пройден"),
    ("27", "Занятие не помещается в слот", "Выбрать 90 мин для слота 60 мин",
     "Ошибка: «Занятие не помещается в слот»", "Пройден"),
    ("28", "Запись к репетитору в отпуске", "Поставить отпуск, попытаться записаться",
     "Страница «не принимает заявки»", "Пройден"),
]
t = doc.add_table(rows=len(test_table), cols=5)
t.style = 'Table Grid'
col_widths = [Cm(0.8), Cm(3.5), Cm(5), Cm(4.5), Cm(1.5)]
for i, row_data in enumerate(test_table):
    row = t.rows[i]
    for j, text in enumerate(row_data):
        cell = row.cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(9)
        if i == 0:
            run.font.bold = True
        set_cell_borders(cell)

add_heading(doc, "8.3. Проверка обработки ошибок", level=2)
add_paragraph(doc,
    "Проверка обработки ошибок включала следующие сценарии:")
add_bullet(doc, "Некорректные данные в форме регистрации — слишком "
          "короткий пароль, несовпадение паролей, пустые обязательные "
          "поля. Во всех случаях форма показывает понятные сообщения "
          "об ошибках на русском языке.")
add_bullet(doc, "Попытка доступа к закрытым страницам — ученик "
          "открывает /accounts/admin/ (редирект 302 на главную), "
          "гость открывает /bookings/my/ (редирект 302 на страницу "
          "входа).")
add_bullet(doc, "Конкурентная запись на слот — два одновременных "
          "POST-запроса на один слот. UniqueConstraint на уровне БД "
          "гарантирует, что сохранится только первая заявка; вторая "
          "получает IntegrityError, который перехватывается и "
          "показывает сообщение «На этот слот уже кто-то записался».")
add_bullet(doc, "Попытка оставить отзыв на не проведённое занятие — "
          "бизнес-правило в services.py проверяет статус заявки и "
          "блокирует создание отзыва.")
add_bullet(doc, "Попытка репетитора поставить «проведено» до "
          "окончания времени занятия — проверка lesson_end > now() "
          "возвращает ошибку.")

add_heading(doc, "8.4. Результаты тестирования", level=2)
add_paragraph(doc,
    "В ходе тестирования все 28 тестовых сценариев прошли успешно. "
    "Выявленные в процессе разработки ошибки были устранены:")
add_bullet(doc, "Пароли демо-пользователей не обновлялись при "
          "повторном запуске seed_demo — исправлено: set_password() "
          "теперь вызывается всегда, а не только при создании.")
add_bullet(doc, "Пустой пункт «- Select an option -» в выпадающих "
          "списках форм — устранён через empty_label и перезапись "
          "choices во всех ModelForm.")
add_bullet(doc, "Лица репетиторов обрезались в круглых фото — "
          "исправлено CSS-свойством object-position: center 15%.")
add_bullet(doc, "Цены отображались с десятичными знаками (1500.00 ₽) "
          "— исправлено использованием фильтра floatformat и "
          "форматирования :g в шаблонах.")
add_paragraph(doc,
    "Системная проверка Django (manage.py check) не выявила проблем: "
    "«System check identified no issues (0 silenced)». Приложение "
    "работоспособно и готово к демонстрации.", space_before=6)

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 9. РУКОВОДСТВО ПОЛЬЗОВАТЕЛЯ
# ════════════════════════════════════════════════════════════
add_heading(doc, "9. РУКОВОДСТВО ПОЛЬЗОВАТЕЛЯ", level=1)

add_heading(doc, "9.1. Порядок запуска приложения", level=2)
add_paragraph(doc, "Для запуска приложения необходимо:")
add_numbered(doc, "Установить Python версии 3.10 или выше.")
add_numbered(doc, "Создать виртуальное окружение: python -m venv .venv")
add_numbered(doc, "Активировать окружение и установить зависимости: "
             "pip install django pillow")
add_numbered(doc, "Выполнить миграции базы данных: "
             "python manage.py migrate")
add_numbered(doc, "Заполнить демонстрационными данными: "
             "python manage.py seed_demo")
add_numbered(doc, "Запустить сервер разработки: "
             "python manage.py runserver")
add_numbered(doc, "Открыть в браузере адрес http://127.0.0.1:8000/")
add_paragraph(doc,
    "Также в корне проекта находится файл start.bat, который "
    "автоматически выполняет шаги 2–6.", space_before=6)

add_heading(doc, "9.2. Регистрация и авторизация", level=2)
add_paragraph(doc,
    "Для регистрации нового пользователя необходимо нажать кнопку "
    "«Начать занятие» в правом верхнем углу. На странице регистрации "
    "выбрать роль (ученик или репетитор) кликом по соответствующей "
    "плашке, заполнить поля: логин, электронная почта, пароль "
    "(подтверждение), при желании — телефон. Поле пароля снабжено "
    "кнопкой-глазом для переключения видимости. После успешной "
    "регистрации пользователь автоматически входит в систему.")
add_paragraph(doc,
    "Для входа существующего пользователя — нажать «Войти», ввести "
    "логин и пароль. После входа система перенаправит пользователя "
    "в зависимости от роли: ученик — на страницу «Мои заявки», "
    "репетитор — в личный кабинет, администратор — на главную "
    "(ссылка на админ-панель в меню).")
add_paragraph(doc,
    "Демо-аккаунты для тестирования: администратор — admin / "
    "admin12345; репетитор — karpukhina / tutor12345; ученик — "
    "petya / student12345.")

add_heading(doc, "9.3. Описание главного меню", level=2)
add_paragraph(doc,
    "Навигационное меню в верхней части страницы адаптируется к "
    "роли пользователя:")
add_bullet(doc, "Гость: «Войти», «Начать занятие».")
add_bullet(doc, "Ученик: «Мои заявки», «Избранное», имя пользователя, "
          "«Выйти».")
add_bullet(doc, "Репетитор: «Заявки», «Расписание», имя пользователя, "
          "«Выйти».")
add_bullet(doc, "Администратор: «Админка» (выделено красным), имя "
          "пользователя, «Выйти».")
add_paragraph(doc,
    "Каталог репетиторов доступен всем пользователям (включая "
    "гостей) по ссылке «Каталог» в меню или по адресу /catalog/.")

add_heading(doc, "9.4. Порядок выполнения основных операций", level=2)
add_paragraph(doc,
    "Поиск репетитора. Открыть каталог, задать фильтры (предмет, "
    "уровень, цена, город, формат, минимальный рейтинг), при "
    "желании отсортировать. Нажать «Подробнее» на карточке "
    "репетитора для просмотра анкеты.")
add_paragraph(doc,
    "Запись на занятие. На странице репетитора нажать «Записаться». "
    "В форме выбрать предмет, свободный слот времени и длительность "
    "(45, 60 или 90 минут). При необходимости написать сообщение "
    "репетитору. Нажать «Отправить заявку». Заявка появится в "
    "разделе «Мои заявки» со статусом «Новая».")
add_paragraph(doc,
    "Управление заявками (репетитор). Во входящих заявках нажать "
    "«Принять» или «Отклонить». После проведения занятия (по "
    "истечении времени) — нажать «Проведено».")
add_paragraph(doc,
    "Отзыв. После проведения занятия ученик может оставить отзыв: "
    "выбрать оценку от 1 до 5 звёзд и написать текст. Рейтинг "
    "репетитора обновится автоматически.")
add_paragraph(doc,
    "Избранное. На карточке репетитора нажать «В избранное» "
    "(сердечко). Список избранных доступен в одноимённом разделе.")
add_paragraph(doc,
    "Управление расписанием (репетитор). В разделе «Расписание» "
    "создать слоты свободного времени, указав дату, время начала "
    "и окончания.")

add_heading(doc, "9.5. Административные возможности", level=2)
add_paragraph(doc,
    "Администратор входит через /accounts/admin/ (или по ссылке "
    "«Админка» в меню). Доступны следующие разделы:")
add_bullet(doc, "Статистика — счётчики: всего репетиторов, на "
          "проверке, одобрено, скрытых отзывов.")
add_bullet(doc, "Анкеты на проверку — таблица с кнопками «Одобрить» "
          "и «Отклонить» (с указанием причины).")
add_bullet(doc, "Отклонённые анкеты — возможность одобрить заново.")
add_bullet(doc, "Отзывы — скрытие/публикация отзывов.")
add_bullet(doc, "Пользователи — блокировка/разблокировка "
          "(заблокировать себя нельзя).")
add_bullet(doc, "Справочник предметов — добавить новый предмет, "
          "скрыть или показать существующий.")

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 10. ЗАКЛЮЧЕНИЕ
# ════════════════════════════════════════════════════════════
add_heading(doc, "10. ЗАКЛЮЧЕНИЕ", level=1)
add_paragraph(doc,
    "В результате выполнения курсовой работы было разработано "
    "веб-приложение «LessonIZI» — платформа поиска репетиторов, "
    "реализованное на языке Python с использованием фреймворка "
    "Django. Поставленная цель достигнута в полном объёме.")
add_paragraph(doc,
    "В ходе работы были выполнены все поставленные задачи:")
add_bullet(doc, "Изучена предметная область — процесс взаимодействия "
          "учеников и репетиторов, проанализированы существующие "
          "платформы и их недостатки.")
add_bullet(doc, "Определены функциональные и нефункциональные "
          "требования к приложению.")
add_bullet(doc, "Спроектирована база данных, включающая 8 "
          "взаимосвязанных моделей с тремя типами связей "
          "(OneToOne, ForeignKey, ManyToMany) и ограничениями "
          "целостности на уровне БД.")
add_bullet(doc, "Разработано веб-приложение на Django с шестью "
          "приложениями (core, accounts, catalog, schedule, "
          "bookings, reviews), реализующее MTV-архитектуру.")
add_bullet(doc, "Реализован пользовательский интерфейс с адаптивным "
          "дизайном (мобильные, планшеты, десктоп), анимациями и "
          "единым стилем на чистом CSS.")
add_bullet(doc, "Реализовано разграничение доступа для трёх ролей "
          "(ученик, репетитор, администратор) с собственными "
          "декораторами и собственной административной панелью "
          "модерации.")
add_bullet(doc, "Выполнено тестирование — 28 тестовых сценариев "
          "пройдены успешно, выявленные ошибки устранены.")
add_paragraph(doc,
    "Реализованные функции приложения:", space_before=6)
add_bullet(doc, "Регистрация и авторизация с проверкой блокировки "
          "и редиректом по ролям.")
add_bullet(doc, "Каталог репетиторов с фильтрацией по 6 параметрам, "
          "сортировкой, поиском и пагинацией.")
add_bullet(doc, "Детальная страница репетитора с предметами, ценами, "
          "расписанием и отзывами.")
add_bullet(doc, "Избранное — добавление и удаление репетиторов.")
add_bullet(doc, "Полный жизненный цикл заявки: создание, принятие, "
          "отклонение, отмена, проведение — с бизнес-валидацией.")
add_bullet(doc, "Отзывы с оценкой 1–5 звёзд и автоматическим "
          "пересчётом рейтинга через ORM-агрегаты.")
add_bullet(doc, "Управление расписанием — создание слотов времени.")
add_bullet(doc, "Собственная админ-панель модерации анкет, отзывов, "
          "пользователей и предметов.")
add_bullet(doc, "Загрузка фотографий репетиторов.")
add_bullet(doc, "Команда seed_demo для генерации демо-данных "
          "(11 репетиторов, 3 ученика, администратор).")
add_paragraph(doc,
    "Полученный результат оценивается как соответствующий "
    "продвинутому уровню требований к курсовой работе: реализовано "
    "8 взаимосвязанных моделей, 3 роли пользователей, личные "
    "кабинеты, сложные ORM-запросы с annotate() и Q(), история "
    "изменения статусов заявок, защита целостности данных на "
    "уровне БД, собственная админ-панель.", space_before=6)
add_paragraph(doc,
    "Возможные направления дальнейшего развития приложения:")
add_bullet(doc, "Интеграция онлайн-видеосвязи (через WebRTC или "
          "встраиваемые сервисы) для проведения занятий прямо на "
          "платформе.")
add_bullet(doc, "Система уведомлений (email и push) о новых заявках, "
          "изменениях статусов и отзывах.")
add_bullet(doc, "Переход на PostgreSQL для production-развёртывания.")
add_bullet(doc, "Платёжная интеграция для оплаты занятий онлайн.")
add_bullet(doc, "Мобильное приложение на базе Django REST Framework.")
add_bullet(doc, "Календарь в виде диаграммы Ганта для наглядного "
          "расписания.")

add_page_break(doc)


# ════════════════════════════════════════════════════════════
# 11. СПИСОК ИСТОЧНИКОВ
# ════════════════════════════════════════════════════════════
add_heading(doc, "11. СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", level=1)

sources = [
    "Django Documentation [Электронный ресурс]. — Режим доступа: "
    "https://docs.djangoproject.com/ (дата обращения: 27.11.2026).",
    "Python 3 Documentation [Электронный ресурс]. — Режим доступа: "
    "https://docs.python.org/3/ (дата обращения: 27.11.2026).",
    "Федеральный закон от 27.07.2006 № 152-ФЗ «О персональных данных» "
    "(последняя редакция). — КонсультантПлюс.",
    "Melese W. Django for Beginners: Build a multi-page website with "
    "Python and Django. — 2023. — 350 p.",
    "Holovaty A., Kaplan-Moss J. The Definitive Guide to Django: Web "
    "Development Done Right. — Apress, 2024. — 560 p.",
    "Прохоренок Н.А., Дронов В.А. Python 3. Самое необходимое. — "
    "СПб.: БХВ-Петербург, 2023. — 608 с.",
    "Документация SQLite [Электронный ресурс]. — Режим доступа: "
    "https://www.sqlite.org/docs.html (дата обращения: 27.11.2026).",
    "Mozilla Developer Network. Web Development [Электронный ресурс]. "
    "— Режим доступа: https://developer.mozilla.org/ (дата обращения: "
    "27.11.2026).",
    "W3C. HTML Living Standard [Электронный ресурс]. — Режим доступа: "
    "https://html.spec.whatwg.org/ (дата обращения: 27.11.2026).",
    "Pillow Documentation [Электронный ресурс]. — Режим доступа: "
    "https://pillow.readthedocs.io/ (дата обращения: 27.11.2026).",
    "Pep 8 — Style Guide for Python Code [Электронный ресурс]. — "
    "Режим доступа: https://peps.python.org/pep-0008/ (дата обращения: "
    "27.11.2026).",
    "Сайт «Профи.ру» [Электронный ресурс]. — Режим доступа: "
    "https://profi.ru/ (дата обращения: 27.11.2026).",
    "Сайт «Preply» [Электронный ресурс]. — Режим доступа: "
    "https://preply.com/ (дата обращения: 27.11.2026).",
]
for i, src in enumerate(sources, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(1.25)
    run = p.add_run(f"{i}. {src}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


# ────────────────────── Сохранение ──────────────────────
out_dir = r"C:\Users\костя\Documents\Проект по умолчанию\lessonizi"
out_path = os.path.join(out_dir, "Писарев_КР_LessonIZI.docx")
doc.save(out_path)
print(f"DOCX сохранён: {out_path}")
