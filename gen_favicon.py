# -*- coding: utf-8 -*-
"""Генератор фавикона LessonIZI: буква «L» на синем градиенте.

Создаёт:
  static/img/favicon.ico   — 16/32/48 в одном файле (для старых браузеров)
  static/img/favicon-32.png
  static/img/favicon-192.png  (Android)
  static/img/favicon-512.png  (PWA)
  static/img/favicon.svg       (современные браузеры)

Запуск: python gen_favicon.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "static", "img")
os.makedirs(OUT, exist_ok=True)

# фирменный синий LessonIZI
BG = (37, 99, 235)        # #2563EB
BG2 = (59, 130, 246)      # #3B82F6
FG = (255, 255, 255)


def find_font(size):
    """Найти жирный шрифт, который есть в системе (Windows)."""
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\seguibd.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\ariblk.ttf",
    ]
    for p in candidates:
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_icon(size):
    """Нарисовать иконку нужного размера: круг с градиентом + буква L."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # фон — скруглённый квадрат (squircle) с вертикальным градиентом
    r = int(size * 0.22)  # радиус скругления
    for y in range(size):
        t = y / size
        col = (
            int(BG[0] + (BG2[0] - BG[0]) * t),
            int(BG[1] + (BG2[1] - BG[1]) * t),
            int(BG[2] + (BG2[2] - BG[2]) * t),
            255,
        )
        draw.line([(0, y), (size, y)], fill=col)

    # маска скруглённого квадрата
    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=255)
    img.putalpha(mask)

    # буква «L» по центру, чуть выше середины
    font_size = int(size * 0.66)
    font = find_font(font_size)
    text = "L"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = (size - th) // 2 - bbox[1] - int(size * 0.04)
    draw.text((tx, ty), text, font=font, fill=FG + (255,))

    return img


# генерируем все размеры
sizes = {16: "favicon-16.png", 32: "favicon-32.png",
         192: "favicon-192.png", 512: "favicon-512.png"}
images = {}
for sz, fn in sizes.items():
    icon = draw_icon(sz)
    icon.save(os.path.join(OUT, fn))
    images[sz] = icon

# favicon.ico — 16, 32, 48 в одном файле
ico_imgs = [images[16], images[32], draw_icon(48)]
images[32].save(os.path.join(OUT, "favicon.ico"),
                format="ICO",
                sizes=[(16, 16), (32, 32), (48, 48)])

print("PNG + ICO готов")

# ── SVG-фавикон (вектор, для современных браузеров) ──
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#{BG[0]:02x}{BG[1]:02x}{BG[2]:02x}"/>
      <stop offset="1" stop-color="#{BG2[0]:02x}{BG2[1]:02x}{BG2[2]:02x}"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#g)"/>
  <text x="32" y="46" text-anchor="middle"
        font-family="Segoe UI, Arial, sans-serif" font-size="44"
        font-weight="bold" fill="#fff">L</text>
</svg>'''
with open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8") as f:
    f.write(svg)
print("SVG готов")
print("Файлы в:", OUT)
