"""Обложки 1200×630 для статей блога (сайт: картинка для соцсетей; Дзен: обложка статьи).

Запуск из папки сайта:  python scripts/make_covers.py   — создаёт public/covers/<slug>.png для статей без обложки.
Флаг --force пересоздаёт все.
"""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "src" / "content" / "blog"
OUT = ROOT / "public" / "covers"
LOGO = ROOT / "public" / "logo.png"
FONT_B = "C:/Windows/Fonts/segoeuib.ttf"
FONT_R = "C:/Windows/Fonts/segoeui.ttf"
W, H = 1200, 630
BG, INK, Y, MUTED = (9, 9, 12), (245, 243, 238), (255, 212, 0), (169, 165, 155)


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def cover(title: str, out: Path):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # радарные круги
    for r in range(120, 900, 110):
        d.ellipse((W - 160 - r, -200 - r, W - 160 + r, -200 + r), outline=(40, 36, 14), width=2)
    d.pieslice((W - 160 - 700, -200 - 700, W - 160 + 700, -200 + 700), 95, 125, fill=(38, 33, 8))
    # заголовок: главная часть до двоеточия — крупно, хвост — мельче
    main, _, tail = title.partition(":")
    size = 72
    while size > 40:
        f = ImageFont.truetype(FONT_B, size)
        lines = wrap(d, main.strip(), f, W - 160)
        if len(lines) <= 3:
            break
        size -= 4
    y = 150 if tail else 190
    for ln in lines:
        d.text((80, y), ln, font=f, fill=INK)
        y += int(size * 1.15)
    if tail.strip():
        f2 = ImageFont.truetype(FONT_R, 34)
        for ln in wrap(d, tail.strip(), f2, W - 160)[:2]:
            d.text((80, y + 14), ln, font=f2, fill=MUTED)
            y += 44
    d.rectangle((80, 92, 150, 98), fill=Y)
    # логотип и подпись
    if LOGO.exists():
        lg = Image.open(LOGO).convert("RGBA").resize((56, 56))
        im.paste(lg, (80, H - 100), lg)
    fb = ImageFont.truetype(FONT_B, 30)
    d.text((150, H - 90), "ClientRadar", font=fb, fill=INK)
    d.text((W - 80 - d.textlength("заказы для фрилансеров из Telegram", font=ImageFont.truetype(FONT_R, 24)), H - 84),
           "заказы для фрилансеров из Telegram", font=ImageFont.truetype(FONT_R, 24), fill=Y)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)


def main():
    force = "--force" in sys.argv
    for md in sorted(BLOG.glob("*.md")):
        out = OUT / f"{md.stem}.png"
        if out.exists() and not force:
            continue
        m = re.search(r'^title:\s*"(.*)"\s*$', md.read_text(encoding="utf-8"), re.M)
        if m:
            cover(m.group(1), out)
            print("обложка:", out.name)


if __name__ == "__main__":
    main()
