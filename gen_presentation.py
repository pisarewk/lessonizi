# -*- coding: utf-8 -*-
"""Генератор презентации по курсовой работе LessonIZI (10 слайдов, 16:9).

Версия 2: без эмодзи, финальный слайд — перспективы развития.
Запуск: python gen_presentation.py
"""
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# ─────────────────── Палитра LessonIZI ───────────────────
C_DARK    = RGBColor(0x0B, 0x12, 0x20)
C_DARK2   = RGBColor(0x11, 0x1D, 0x3B)
C_CARD_D  = RGBColor(0x0F, 0x18, 0x2E)
C_BLUE    = RGBColor(0x25, 0x63, 0xEB)
C_BLUE_LT = RGBColor(0xEF, 0xF4, 0xFF)
C_BLUE_MD = RGBColor(0x3B, 0x82, 0xF6)
C_INK     = RGBColor(0x0F, 0x17, 0x2A)
C_TEXT    = RGBColor(0x33, 0x41, 0x55)
C_MUTED   = RGBColor(0x64, 0x74, 0x8B)
C_LINE    = RGBColor(0xE2, 0xE8, 0xF0)
C_WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
C_GREEN   = RGBColor(0x10, 0xB9, 0x81)
C_GREEN_LT= RGBColor(0xEC, 0xFD, 0xF5)
C_GREEN_D = RGBColor(0x15, 0x80, 0x5E)
C_RED     = RGBColor(0xEF, 0x44, 0x44)
C_RED_LT  = RGBColor(0xFE, 0xF2, 0xF2)
C_AMBER   = RGBColor(0xF5, 0x9E, 0x0B)
C_AMBER_LT= RGBColor(0xFF, 0xFB, 0xEB)
C_VIOLET  = RGBColor(0x8B, 0x5C, 0xF6)
C_VIOLET_LT = RGBColor(0xF5, 0xF3, 0xFF)

# цвета кода (тёмная тема)
K_DEF = RGBColor(0xDC, 0xE3, 0xF2)
K_COM = RGBColor(0x6A, 0x99, 0x55)
K_STR = RGBColor(0xE8, 0xB4, 0x5A)
K_KWD = RGBColor(0x82, 0xAA, 0xFF)
K_NUM = RGBColor(0xF7, 0x8C, 0x6C)

F_HEAD = "Segoe UI"
F_BODY = "Segoe UI"
F_MONO = "Consolas"

SW, SH = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


# ─────────────────── Вспомогательные функции ───────────────────
def new_slide(bg=C_WHITE):
    slide = prs.slides.add_slide(BLANK)
    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0,
                               Inches(SW), Inches(SH))
    r.fill.solid()
    r.fill.fore_color.rgb = bg
    r.line.fill.background()
    r.shadow.inherit = False
    return slide


def shape(slide, kind, x, y, w, h, fill=None, line=None, line_w=1.0,
          radius=None):
    sp = slide.shapes.add_shape(kind, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    if radius is not None:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    return sp


def card(slide, x, y, w, h, fill=C_WHITE, line=C_LINE, radius=0.09):
    return shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h,
                 fill=fill, line=line, line_w=1.0, radius=radius)


def set_text(tf, paragraphs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    first = True
    for para in paragraphs:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        runs = para[:-1] if isinstance(para[-1], (int, float)) else para
        space_after = para[-1] if isinstance(para[-1], (int, float)) else 0
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = 1.06
        for (text, size, bold, color, font) in runs:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
            r.font.name = font
    return tf


def text_in(sp, paragraphs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
            m=0.1):
    tf = sp.text_frame
    tf.margin_left = Inches(m)
    tf.margin_right = Inches(m)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    return set_text(tf, paragraphs, align=align, anchor=anchor)


def textbox(slide, x, y, w, h, paragraphs, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return set_text(tf, paragraphs, align=align, anchor=anchor)


def R(t, s, b, c, f=F_BODY):
    return (t, s, b, c, f)


KEYWORDS = {"def", "class", "return", "if", "else", "elif", "for", "in",
            "import", "from", "not", "and", "or", "None", "True", "False",
            "with", "as", "raise", "try", "except", "lambda"}
TOKEN_RE = re.compile(
    r'(#.*$)|("[^"]*"|\'[^\']*\')|\b([A-Za-z_]\w*)\b|(\d+)')


def hl_line(line):
    segs, pos = [], 0
    for m in TOKEN_RE.finditer(line):
        if m.start() > pos:
            segs.append((line[pos:m.start()], K_DEF))
        if m.group(1):
            segs.append((m.group(1), K_COM))
        elif m.group(2):
            segs.append((m.group(2), K_STR))
        elif m.group(3):
            w = m.group(3)
            col = K_KWD if w in KEYWORDS else K_DEF
            segs.append((w, col))
        elif m.group(4):
            segs.append((m.group(4), K_NUM))
        pos = m.end()
    if pos < len(line):
        segs.append((line[pos:], K_DEF))
    if not segs:
        segs = [(" ", K_DEF)]
    return segs


def code_card(slide, x, y, w, h, title, code, size=10.5):
    card(slide, x, y, w, h, fill=C_CARD_D, line=RGBColor(0x1E, 0x2A, 0x4A),
         radius=0.06)
    for i, col in enumerate((RGBColor(0xFF, 0x5F, 0x57),
                             RGBColor(0xFE, 0xBC, 0x2E),
                             RGBColor(0x28, 0xC8, 0x40))):
        shape(slide, MSO_SHAPE.OVAL, x + 0.18 + i * 0.22, y + 0.16,
              0.11, 0.11, fill=col)
    textbox(slide, x + 0.95, y + 0.11, w - 1.1, 0.25,
            [[R(title, 9.5, True, RGBColor(0x8B, 0x99, 0xB8), F_MONO)]])
    shape(slide, MSO_SHAPE.RECTANGLE, x + 0.14, y + 0.42, w - 0.28, 0.012,
          fill=RGBColor(0x1E, 0x2A, 0x4A))
    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.52),
                                  Inches(w - 0.4), Inches(h - 0.6))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = 0
    tf.margin_top = 0
    paragraphs = []
    for line in code.strip("\n").split("\n"):
        segs = hl_line(line)
        paragraphs.append([(t, size, False, c, F_MONO) for t, c in segs] + [0])
    set_text(tf, paragraphs)


def header(slide, chip_text, title, num, accent=C_BLUE):
    d = shape(slide, MSO_SHAPE.OVAL, SW - 1.9, -1.3, 3.0, 3.0, fill=C_BLUE_LT)
    d2 = shape(slide, MSO_SHAPE.OVAL, SW - 0.85, -0.75, 1.5, 1.5,
               fill=RGBColor(0xDC, 0xE7, 0xFF))
    chip = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.55, 0.42,
                 0.24 + 0.115 * len(chip_text), 0.36, fill=accent, radius=0.5)
    text_in(chip, [[R(chip_text, 11, True, C_WHITE)]], align=PP_ALIGN.CENTER)
    textbox(slide, 0.55, 0.88, 11.0, 0.6, [[R(title, 29, True, C_INK, F_HEAD)]])
    shape(slide, MSO_SHAPE.RECTANGLE, 0.55, 7.12, SW - 1.1, 0.012, fill=C_LINE)
    textbox(slide, 0.55, 7.18, 8.0, 0.3,
            [[R("LessonIZI — платформа поиска репетиторов  •  "
                "Писарев К.А., ПРИ-201", 9, False, C_MUTED)]])
    nb = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 12.45, 7.16, 0.55, 0.3,
               fill=C_BLUE_LT, radius=0.5)
    text_in(nb, [[R(f"{num} / 10", 9, True, C_BLUE)]], align=PP_ALIGN.CENTER)


def arrow_r(slide, x, y, w=0.55, h=0.3, fill=RGBColor(0xCB, 0xD5, 0xE1)):
    return shape(slide, MSO_SHAPE.RIGHT_ARROW, x, y, w, h, fill=fill)


def arrow_d(slide, x, y, h=0.45, w=0.32, fill=RGBColor(0xCB, 0xD5, 0xE1)):
    return shape(slide, MSO_SHAPE.DOWN_ARROW, x, y, w, h, fill=fill)


def connect(slide, x1, y1, x2, y2, color=RGBColor(0x94, 0xA3, 0xB8),
            wpt=1.4):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),
                                   Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(wpt)
    c.shadow.inherit = False
    return c


def lbl(slide, x, y, text, color=C_MUTED, size=8.5, w=0.6, bold=True):
    textbox(slide, x, y, w, 0.25, [[R(text, size, bold, color)]],
            align=PP_ALIGN.CENTER)


# ════════════════════════════════════════════════════════════
# СЛАЙД 1 — Титульный
# ════════════════════════════════════════════════════════════
s = new_slide(C_DARK)
shape(s, MSO_SHAPE.OVAL, 9.2, -2.2, 6.4, 6.4, fill=C_DARK2)
shape(s, MSO_SHAPE.OVAL, 10.9, -0.9, 3.4, 3.4, fill=RGBColor(0x16, 0x28, 0x55))
shape(s, MSO_SHAPE.OVAL, -1.6, 5.4, 4.2, 4.2, fill=C_DARK2)
shape(s, MSO_SHAPE.OVAL, 12.35, 5.9, 0.5, 0.5, fill=C_BLUE)

chip = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.85, 0.95, 4.6, 0.44,
             fill=RGBColor(0x1B, 0x2C, 0x59), radius=0.5)
text_in(chip, [[R("КУРСОВАЯ РАБОТА  •  PYTHON + DJANGO  •  2026",
                  10.5, True, RGBColor(0x9D, 0xB8, 0xFF))]],
        align=PP_ALIGN.CENTER)

textbox(s, 0.82, 1.75, 7.6, 1.5,
        [[R("Lesson", 58, True, C_WHITE, F_HEAD),
          R("IZI", 58, True, C_BLUE_MD, F_HEAD)]])
textbox(s, 0.85, 2.95, 7.3, 0.6,
        [[R("Платформа поиска репетиторов", 23, True,
            RGBColor(0xCB, 0xD5, 0xE1), F_HEAD)]])
textbox(s, 0.85, 3.62, 6.9, 0.9,
        [[R("Веб-приложение на Django: каталог анкет с фильтрами, "
            "расписание и онлайн-запись, отзывы и роли пользователей",
            13.5, False, RGBColor(0x8A, 0x9A, 0xBD))]])

code_card(s, 8.05, 2.2, 4.55, 3.0, "bookings/models.py", '''
class LessonRequest(models.Model):
    student = models.ForeignKey(StudentProfile)
    slot = models.ForeignKey(TimeSlot)
    duration = models.IntegerField(
        choices=[(45, "45 мин"), (60, "60 мин")])
    price = models.DecimalField(max_digits=8)
    status = models.CharField(choices=STATUSES)
''', size=10)

card(s, 0.85, 5.35, 7.1, 1.5, fill=RGBColor(0x10, 0x1A, 0x33),
     line=RGBColor(0x22, 0x30, 0x55), radius=0.12)
textbox(s, 1.15, 5.55, 6.6, 0.4,
        [[R("Писарев Константин Андреевич", 15, True, C_WHITE, F_HEAD),
          R("   группа ПРИ-201", 12.5, False, RGBColor(0x8A, 0x9A, 0xBD))]])
textbox(s, 1.15, 6.0, 6.6, 0.35,
        [[R("Руководитель: М.В. Моргунов, доцент, канд. техн. наук",
            11.5, False, RGBColor(0x8A, 0x9A, 0xBD))]])
textbox(s, 1.15, 6.38, 6.6, 0.35,
        [[R("БГИТУ • Институт цифрового развития • Кафедра ПИиЦТ",
            11.5, False, RGBColor(0x64, 0x74, 0x8B))]])

# ════════════════════════════════════════════════════════════
# СЛАЙД 2 — Проблема и актуальность
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "АКТУАЛЬНОСТЬ", "Проблема и решение", 2)

textbox(s, 0.55, 1.62, 5.6, 0.35,
        [[R("Как обычно ищут репетитора", 14, True, C_RED)]])
problems = [
    ("Высокие комиссии",
     "Известные платформы забирают до 100 % стоимости первого занятия"),
    ("Запись через переписку",
     "Свободного расписания не видно — время согласовывают в чатах"),
    ("Анкеты никто не проверяет",
     "Отзывы легко накрутить, а риск нарваться на недобросовестного "
     "преподавателя высокий"),
]
py = 2.05
for t, d in problems:
    card(s, 0.55, py, 5.6, 1.28, fill=C_RED_LT,
         line=RGBColor(0xFE, 0xD7, 0xD7))
    mk = shape(s, MSO_SHAPE.OVAL, 0.85, py + 0.24, 0.34, 0.34, fill=C_RED)
    text_in(mk, [[R("–", 15, True, C_WHITE)]], align=PP_ALIGN.CENTER, m=0)
    textbox(s, 1.4, py + 0.18, 4.6, 0.4, [[R(t, 13.5, True, C_INK)]])
    textbox(s, 1.4, py + 0.58, 4.55, 0.65, [[R(d, 10.5, False, C_MUTED)]])
    py += 1.46

arrow_r(s, 6.35, 3.6, 0.75, 0.5, fill=C_BLUE)

textbox(s, 7.2, 1.62, 5.6, 0.35,
        [[R("Что предлагает LessonIZI", 14, True, C_GREEN_D)]])
solutions = [
    ("Бесплатно для всех",
     "Сервис не берёт комиссию ни с учеников, ни с репетиторов"),
    ("Открытое расписание",
     "Репетитор сам открывает слоты, ученик записывается в два клика"),
    ("Модерация анкет",
     "Прежде чем попасть в каталог, анкета проходит проверку "
     "администратора"),
]
py = 2.05
for t, d in solutions:
    card(s, 7.2, py, 5.6, 1.28, fill=C_GREEN_LT,
         line=RGBColor(0xC7, 0xF2, 0xE0))
    mk = shape(s, MSO_SHAPE.OVAL, 7.5, py + 0.24, 0.34, 0.34, fill=C_GREEN)
    text_in(mk, [[R("+", 15, True, C_WHITE)]], align=PP_ALIGN.CENTER, m=0)
    textbox(s, 8.05, py + 0.18, 4.6, 0.4, [[R(t, 13.5, True, C_INK)]])
    textbox(s, 8.05, py + 0.58, 4.55, 0.65, [[R(d, 10.5, False, C_MUTED)]])
    py += 1.46

bar = card(s, 0.55, 6.35, 12.25, 0.62, fill=C_BLUE_LT, line=None, radius=0.16)
text_in(bar, [[R("Заниматься с репетитором приходится почти каждому "
                 "выпускнику — а удобного и честного сервиса для поиска "
                 "до сих пор нет. ", 12.5, True, C_BLUE),
               R("Это и есть актуальность работы.", 12, False, C_MUTED)]],
        align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════
# СЛАЙД 3 — Цель и задачи
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "ПОСТАНОВКА ЗАДАЧИ", "Цель и задачи работы", 3)

goal = card(s, 0.55, 1.62, 12.25, 1.28, fill=C_DARK, line=None, radius=0.1)
textbox(s, 0.95, 1.98, 0.7, 0.7,
        [[R("ЦЕЛЬ", 13, True, C_BLUE_MD, F_HEAD)]])
textbox(s, 1.95, 1.82, 10.6, 0.45,
        [[R("Разработать веб-приложение «Платформа поиска репетиторов» "
            "на Python и Django", 14.5, True, C_WHITE)]])
textbox(s, 1.95, 2.28, 10.6, 0.55,
        [[R("с каталогом и фильтрами, записью через расписание, отзывами "
            "и тремя ролями пользователей", 12, False,
            RGBColor(0x9D, 0xB0, 0xD3))]])

tasks = [
    ("1", "Разобраться в предметной области",
     "Как ученики ищут репетиторов и что с этим не так"),
    ("2", "Спроектировать базу данных",
     "Восемь связанных моделей и ER-диаграмма"),
    ("3", "Написать бизнес-логику",
     "Жизненный цикл заявки и проверка всех правил"),
    ("4", "Сделать интерфейс",
     "Адаптивная вёрстка для телефона и компьютера"),
    ("5", "Разделить права доступа",
     "Три роли и своя панель администратора"),
    ("6", "Протестировать приложение",
     "Прогнать основные сценарии и исправить ошибки"),
]
tw, gap = 3.94, 0.2
ty = 3.18
for i, (n, t, d) in enumerate(tasks):
    col, row = i % 3, i // 3
    x = 0.55 + col * (tw + gap)
    y = ty + row * 1.85
    card(s, x, y, tw, 1.65)
    nb = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.22, y + 0.22, 0.42,
               0.42, fill=C_BLUE_LT, radius=0.3)
    text_in(nb, [[R(n, 14, True, C_BLUE)]], align=PP_ALIGN.CENTER, m=0)
    textbox(s, x + 0.78, y + 0.24, tw - 1.0, 0.45, [[R(t, 12.5, True, C_INK)]])
    textbox(s, x + 0.22, y + 0.82, tw - 0.44, 0.75, [[R(d, 10.5, False, C_MUTED)]])

# ════════════════════════════════════════════════════════════
# СЛАЙД 4 — Архитектура
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "АРХИТЕКТУРА", "Структура Django-проекта", 4)

flow = ["Браузер", "urls.py", "views.py", "services.py", "models.py", "SQLite"]
fx = 0.55
for i, name in enumerate(flow):
    fillc = C_BLUE if i in (0, 5) else C_BLUE_LT
    txtc = C_WHITE if i in (0, 5) else C_BLUE
    ch = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, fx, 1.72, 1.75, 0.5,
               fill=fillc, radius=0.3)
    text_in(ch, [[R(name, 12, True, txtc, F_MONO)]], align=PP_ALIGN.CENTER, m=0)
    if i < 5:
        arrow_r(s, fx + 1.8, 1.82, 0.32, 0.3)
    fx += 2.07
textbox(s, 0.55, 2.3, 12.2, 0.3,
        [[R("Запрос проходит стандартный путь Django: адрес → "
            "представление → сервисный слой → модель → база данных",
            10.5, False, C_MUTED)]])

apps = [
    ("core", "Главная страница, общий шаблон base.html, декораторы прав"),
    ("accounts", "Пользователи и роли, профили, кабинеты, админ-панель"),
    ("catalog", "Анкеты, фильтры каталога, избранное, рейтинг"),
    ("schedule", "Слоты свободного времени репетиторов"),
    ("bookings", "Заявки на занятия, статусы, бизнес-правила"),
    ("reviews", "Отзывы с оценкой 1–5, ответы, средний балл"),
]
aw, ah = 3.94, 1.95
for i, (name, d) in enumerate(apps):
    col, row = i % 3, i // 3
    x = 0.55 + col * (aw + 0.2)
    y = 2.85 + row * 2.15
    card(s, x, y, aw, ah)
    shape(s, MSO_SHAPE.RECTANGLE, x + 0.02, y + 0.3, 0.055, ah - 0.6,
          fill=C_BLUE if i < 2 else (C_VIOLET if i == 2 else
                                     (C_AMBER if i == 3 else
                                      (C_GREEN if i == 4 else C_RED))))
    textbox(s, x + 0.28, y + 0.28, aw - 0.56, 0.45,
            [[R(name, 15, True, C_INK, F_MONO)]])
    shape(s, MSO_SHAPE.RECTANGLE, x + 0.28, y + 0.82, 0.5, 0.022, fill=C_LINE)
    textbox(s, x + 0.28, y + 0.98, aw - 0.56, 0.85,
            [[R(d, 11.5, False, C_TEXT)]])

# ════════════════════════════════════════════════════════════
# СЛАЙД 5 — ER-диаграмма
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "БАЗА ДАННЫХ", "Модель данных (ER-схема)", 5)

ent = {}


def entity(name, x, y, w, fields, accent):
    h = max(0.72, 0.62 + 0.185 * (fields.count(",") + 1))
    bx = card(s, x, y, w, h, fill=C_WHITE, line=accent, radius=0.14)
    tf = bx.text_frame
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.05)
    paras = [[R(name, 11.5, True, accent, F_MONO)],
             [R(fields, 8, False, C_MUTED, F_MONO)]]
    set_text(tf, paras, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    ent[name] = (x, y, w, h)
    return bx


entity("User", 5.62, 1.5, 2.1, "role, is_blocked", C_BLUE)
entity("TutorProfile", 1.95, 2.62, 2.45, "анкета, фото, модерация", C_BLUE)
entity("StudentProfile", 8.95, 2.62, 2.45, "класс, цель, город", C_BLUE)
entity("Subject", 0.5, 3.98, 1.75, "справочник", C_VIOLET)
entity("TutorSubject", 2.65, 3.98, 2.15, "цены 45/60/90", C_VIOLET)
entity("TimeSlot", 5.3, 3.98, 2.0, "start, end, статус", C_AMBER)
entity("Favorite", 10.95, 3.98, 1.85, "избранное", C_VIOLET)
entity("LessonRequest", 5.05, 5.18, 2.6, "заявка, цена, статус", C_GREEN)
entity("Review", 5.35, 6.28, 2.0, "оценка 1–5", C_RED)

C_CONN = RGBColor(0x9D, 0xAA, 0xC2)


def epos(name, side):
    x, y, w, h = ent[name]
    return {"l": (x, y + h / 2), "r": (x + w, y + h / 2),
            "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[side]


def link(a, sa, b, sb, label, lx, ly):
    x1, y1 = epos(a, sa)
    x2, y2 = epos(b, sb)
    connect(s, x1, y1, x2, y2, C_CONN, 1.3)
    lbl(s, lx, ly, label)


link("User", "b", "TutorProfile", "t", "1:1", 4.15, 1.98)
link("User", "b", "StudentProfile", "t", "1:1", 9.05, 1.98)
link("TutorProfile", "b", "TutorSubject", "t", "1:N", 2.6, 3.6)
link("TutorProfile", "r", "TimeSlot", "t", "1:N", 4.6, 3.42)
link("Subject", "r", "TutorSubject", "l", "1:N", 1.75, 3.72)
link("TutorSubject", "b", "LessonRequest", "l", "1:N", 3.7, 4.85)
link("TimeSlot", "b", "LessonRequest", "t", "1:N", 6.1, 4.78)
link("StudentProfile", "b", "Favorite", "t", "1:N", 11.6, 3.6)
link("StudentProfile", "b", "LessonRequest", "r", "1:N", 9.1, 4.85)
link("LessonRequest", "b", "Review", "t", "1:1", 6.15, 6.02)

lg = card(s, 0.5, 5.55, 4.1, 1.15, fill=C_BLUE_LT, line=None, radius=0.12)
text_in(lg, [[R("Связи", 11, True, C_BLUE)],
             [R("1:1 — один-к-одному   •   1:N — один-ко-многим",
                9.5, False, C_TEXT)],
             [R("UniqueConstraint: на один слот — одна активная заявка",
                9.5, True, C_BLUE)]],
      anchor=MSO_ANCHOR.MIDDLE, m=0.14)

# ════════════════════════════════════════════════════════════
# СЛАЙД 6 — Жизненный цикл заявки
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "БИЗНЕС-ЛОГИКА", "Жизненный цикл заявки", 6)

stages = [
    ("Новая", "pending", C_AMBER, C_AMBER_LT),
    ("Принята", "accepted", C_BLUE, C_BLUE_LT),
    ("Проведена", "completed", C_GREEN, C_GREEN_LT),
    ("Отзыв", "review", C_VIOLET, C_VIOLET_LT),
]
sx = 0.55
for i, (t, en, accent, lt) in enumerate(stages):
    bx = card(s, sx, 1.95, 2.5, 1.15, fill=lt, line=accent, radius=0.14)
    text_in(bx, [[R(t, 15.5, True, accent)],
                 [R(en, 10, True, C_MUTED, F_MONO)]],
            align=PP_ALIGN.CENTER)
    if i < 3:
        arrow_r(s, sx + 2.56, 2.35, 0.68, 0.34, fill=accent)
    sx += 3.25

arrow_d(s, 1.66, 3.25, 0.42, 0.3, fill=C_RED)
rb = card(s, 0.55, 3.78, 2.5, 1.05, fill=C_RED_LT, line=C_RED, radius=0.14)
text_in(rb, [[R("Отклонена", 12.5, True, C_RED)],
             [R("rejected — слот снова свободен", 9.5, False, C_MUTED)]],
        align=PP_ALIGN.CENTER)

arrow_d(s, 4.9, 3.25, 0.42, 0.3, fill=RGBColor(0x64, 0x74, 0x8B))
cb = card(s, 3.8, 3.78, 2.5, 1.05, fill=RGBColor(0xF1, 0xF5, 0xF9),
          line=RGBColor(0x64, 0x74, 0x8B), radius=0.14)
text_in(cb, [[R("Отменена", 12.5, True, RGBColor(0x47, 0x55, 0x69))],
             [R("учеником или репетитором", 9.5, False, C_MUTED)]],
        align=PP_ALIGN.CENTER)

textbox(s, 7.1, 3.55, 5.7, 1.4,
        [[R("Каждый переход — это отдельная функция в "
            "bookings/services.py: ", 11.5, False, C_TEXT),
          R("create_request, accept_request, reject_request, "
            "cancel_request, complete_request", 11.5, True, C_BLUE, F_MONO)]])

rules = card(s, 0.55, 5.12, 12.25, 1.75, fill=C_DARK, line=None, radius=0.1)
textbox(s, 0.9, 5.3, 11.5, 0.35,
        [[R("Бизнес-правила (проверяются до сохранения в базу)",
            13, True, C_WHITE)]])
rules_items = [
    "Один слот — только одна активная заявка (UniqueConstraint)",
    "Занятие 45/60/90 минут обязано поместиться в слот",
    "«Проведено» можно поставить только после окончания времени занятия",
    "К репетитору в отпуске или на больничном записаться нельзя",
]
for i, t in enumerate(rules_items):
    col, row = i % 2, i // 2
    textbox(s, 0.95 + col * 6.0, 5.74 + row * 0.5, 5.8, 0.45,
            [[R("—  ", 11, True, C_BLUE_MD),
              R(t, 11, False, RGBColor(0xC7, 0xD2, 0xE8))]])

# ════════════════════════════════════════════════════════════
# СЛАЙД 7 — Код: модели и защита данных
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "КОД #1", "Модели и защита на уровне БД", 7)

code_card(s, 0.55, 1.62, 6.95, 5.25, "bookings/models.py", '''
class LessonRequest(models.Model):
    """Заявка ученика на занятие."""

    student = models.ForeignKey(StudentProfile,
                                on_delete=models.CASCADE)
    tutor_subject = models.ForeignKey(TutorSubject,
                                      on_delete=models.PROTECT)
    slot = models.ForeignKey(TimeSlot, on_delete=models.PROTECT)
    duration = models.PositiveSmallIntegerField(
        choices=[(45, "45 минут"), (60, "60 минут"),
                 (90, "90 минут")])
    price = models.DecimalField(max_digits=8, decimal_places=2)
    lesson_start = models.DateTimeField()
    status = models.CharField(max_length=25,
                              choices=STATUS_CHOICES)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["slot"],
                condition=Q(status__in=["pending",
                                        "accepted"]),
                name="one_active_request_per_slot",
            ),
        ]
''', size=10.5)

pts = [
    ("Уникальный слот",
     "UniqueConstraint с условием: активная заявка (pending / accepted) "
     "на слот может быть только одна"),
    ("Защита от гонок",
     "Даже если два ученика нажмут кнопку одновременно, база сохранит "
     "только первую заявку — вторая получит понятное сообщение об ошибке"),
    ("PROTECT вместо CASCADE",
     "Нельзя удалить предмет или слот, по которым есть заявки — "
     "история занятий не потеряется"),
]
py = 1.75
for t, d in pts:
    card(s, 7.75, py, 5.05, 1.56)
    shape(s, MSO_SHAPE.RECTANGLE, 8.0, py + 0.3, 0.22, 0.22, fill=C_BLUE,
          radius=None)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.0, py + 0.3, 0.22, 0.22,
          fill=C_BLUE, radius=0.3)
    textbox(s, 8.4, py + 0.22, 4.2, 0.4, [[R(t, 12.5, True, C_INK)]])
    textbox(s, 8.0, py + 0.68, 4.6, 0.85, [[R(d, 10.5, False, C_MUTED)]])
    py += 1.76

ok = card(s, 7.75, py, 5.05, 0.62, fill=C_GREEN_LT, line=None, radius=0.18)
text_in(ok, [[R("Правила дублируются на трёх уровнях: форма → сервис → "
                "база данных", 11, True, C_GREEN_D)]],
        align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════
# СЛАЙД 8 — Код: ORM-запросы
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "КОД #2", "ORM: рейтинг и умные фильтры", 8)

code_card(s, 0.55, 1.62, 6.95, 3.0, "catalog/services.py", '''
def get_tutors_with_rating():
    return (TutorProfile.objects
        .filter(moderation_status="approved")
        .annotate(
            avg_rating=Avg(
                "subjects__requests__review__rating"),
            reviews_count=Count(
                "subjects__requests__review"))
        .select_related("user")
        .prefetch_related("subjects__subject")
        .distinct())
''', size=11)

code_card(s, 0.55, 4.8, 6.95, 2.05, "фильтры каталога", '''
# формат «оба» подходит и онлайн, и очно — логика ИЛИ
tutors.filter(Q(format=fmt) | Q(format="both"))

# поиск без учёта регистра + пагинация
tutors.filter(city__iexact=city.strip())
Paginator(tutors, 6).get_page(request.GET.get("page"))
''', size=11)

pts = [
    ("Рейтинг не хранится, а считается",
     "annotate() с Avg и Count идёт по цепочке связей анкета → предмет → "
     "заявка → отзыв, поэтому цифра всегда совпадает с реальными отзывами"),
    ("Без проблемы N+1 запросов",
     "select_related и prefetch_related достают связанные данные "
     "за фиксированное число обращений к базе"),
    ("Шесть фильтров одновременно",
     "предмет, цена от/до, уровень, город, формат, минимальный рейтинг — "
     "плюс три варианта сортировки"),
]
py = 1.75
for t, d in pts:
    card(s, 7.75, py, 5.05, 1.66)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.0, py + 0.28, 0.22, 0.22,
          fill=C_VIOLET, radius=0.3)
    textbox(s, 8.4, py + 0.2, 4.2, 0.4, [[R(t, 12.5, True, C_INK)]])
    textbox(s, 8.0, py + 0.66, 4.6, 0.95, [[R(d, 10.5, False, C_MUTED)]])
    py += 1.86

# ════════════════════════════════════════════════════════════
# СЛАЙД 9 — Роли и безопасность
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "ДОСТУП", "Три роли и защита данных", 9)

roles = [
    ("У", "Ученик", C_BLUE, C_BLUE_LT,
     ["Каталог с фильтрами и поиском", "Избранные репетиторы",
      "Запись на занятие (заявка)", "Отзывы после занятий",
      "Редактирование своего профиля"]),
    ("Р", "Репетитор", C_GREEN, C_GREEN_LT,
     ["Анкета: образование, стаж, фото", "Предметы и цены 45/60/90",
      "Слоты расписания", "Принятие и отклонение заявок",
      "Статусы «отпуск» и «больничный»"]),
    ("А", "Администратор", C_RED, C_RED_LT,
     ["Модерация анкет", "Сокрытие отзывов",
      "Блокировка пользователей", "Справочник предметов",
      "Своя панель /accounts/admin/"]),
]
rw = 3.94
for i, (letter, t, accent, lt, items) in enumerate(roles):
    x = 0.55 + i * (rw + 0.2)
    card(s, x, 1.62, rw, 3.3, fill=lt, line=accent, radius=0.08)
    bd = shape(s, MSO_SHAPE.OVAL, x + 0.25, 1.84, 0.52, 0.52, fill=accent)
    text_in(bd, [[R(letter, 16, True, C_WHITE)]], align=PP_ALIGN.CENTER, m=0)
    textbox(s, x + 0.92, 1.92, rw - 1.1, 0.45, [[R(t, 16, True, accent)]])
    paras = []
    for it in items:
        paras.append([R("•  ", 11, True, accent),
                      R(it, 11, False, C_TEXT)] + [4])
    textbox(s, x + 0.28, 2.5, rw - 0.56, 2.3, paras)

textbox(s, 0.55, 5.15, 12.2, 0.35,
        [[R("Безопасность", 14, True, C_INK)]])
secs = [
    ("PBKDF2 — хеширование паролей", 3.0),
    ("CSRF-токены во всех формах", 2.9),
    ("is_blocked — блокировка входа", 3.0),
    ("декораторы доступа по ролям", 2.75),
    ("чужие записи недоступны", 2.4),
]
sx = 0.55
for (t, w) in secs:
    ch = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, sx, 5.55, w, 0.55,
               fill=C_DARK, radius=0.5)
    text_in(ch, [[R(t, 10, True, RGBColor(0xC7, 0xD2, 0xE8))]],
            align=PP_ALIGN.CENTER, m=0.08)
    sx += w + 0.2

note = card(s, 0.55, 6.35, 12.25, 0.6, fill=C_BLUE_LT, line=None, radius=0.16)
text_in(note, [[R("Свой класс входа ", 11.5, False, C_TEXT),
                R("LessonIZILoginView", 11.5, True, C_BLUE, F_MONO),
                R(": не пускает заблокированных пользователей и после входа "
                  "перенаправляет каждого по его роли", 11.5, False, C_TEXT)]],
        align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════
# СЛАЙД 10 — Перспективы развития
# ════════════════════════════════════════════════════════════
s = new_slide()
header(s, "ПЕРСПЕКТИВЫ", "Как я буду развивать проект", 10)

textbox(s, 0.55, 1.66, 12.2, 0.4,
        [[R("Приложение работает, но это только первая версия. "
            "Работу над проектом планирую продолжить:", 13, False, C_TEXT)]])

roadmap = [
    ("Ближайшие шаги", C_BLUE, C_BLUE_LT, [
        "Уведомления о новых заявках на электронную почту",
        "Поиск не только по анкете, но и по свободным слотам",
        "Тёмная тема интерфейса",
        "Восстановление пароля через письмо",
    ]),
    ("Затем", C_GREEN, C_GREEN_LT, [
        "Видеозанятия прямо на платформе (WebRTC)",
        "Онлайн-оплата занятий",
        "Переход с SQLite на PostgreSQL и запуск через Docker",
    ]),
    ("В долгой перспективе", C_VIOLET, C_VIOLET_LT, [
        "REST API на Django REST Framework",
        "Мобильное приложение для учеников",
        "Чат ученика с репетитором внутри сайта",
        "Подбор репетитора по цели обучения",
    ]),
]
rwd = 3.94
for i, (t, accent, lt, items) in enumerate(roadmap):
    x = 0.55 + i * (rwd + 0.2)
    card(s, x, 2.25, rwd, 3.6, fill=lt, line=accent, radius=0.08)
    # кружок-этап
    bd = shape(s, MSO_SHAPE.OVAL, x + 0.25, 2.5, 0.4, 0.4, fill=accent)
    text_in(bd, [[R(str(i + 1), 13, True, C_WHITE)]],
            align=PP_ALIGN.CENTER, m=0)
    textbox(s, x + 0.8, 2.52, rwd - 1.0, 0.4, [[R(t, 14.5, True, accent)]])
    shape(s, MSO_SHAPE.RECTANGLE, x + 0.28, 3.1, rwd - 0.56, 0.02,
          fill=accent)
    paras = []
    for it in items:
        paras.append([R("•  ", 11.5, True, accent),
                      R(it, 11.5, False, C_TEXT)] + [7])
    textbox(s, x + 0.3, 3.3, rwd - 0.6, 2.4, paras)
    if i < 2:
        arrow_r(s, x + rwd + 0.02, 3.9, 0.16, 0.26, fill=C_MUTED)

fin = card(s, 0.55, 6.15, 12.25, 0.8, fill=C_DARK, line=None, radius=0.12)
text_in(fin, [[R("Спасибо за внимание!", 17, True, C_WHITE, F_HEAD),
               R("      Готов ответить на вопросы и показать приложение "
                 "вживую: ", 12, False, RGBColor(0x9D, 0xB0, 0xD3)),
               R("python manage.py runserver", 12, True, C_BLUE_MD, F_MONO)]],
        align=PP_ALIGN.CENTER)

# ─────────────────── Сохранение ───────────────────
out = r"C:\Users\костя\Documents\Проект по умолчанию\lessonizi\Писарев_Презентация_LessonIZI.pptx"
prs.save(out)
print("PPTX saved:", out)
