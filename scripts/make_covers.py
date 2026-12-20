"""Обложки статей блога.

Запуск из папки сайта:  python scripts/make_covers.py [--force]

Если для статьи есть запись в covers-src/covers.json и фото covers-src/<slug>.jpg,
обложка — чистое живое фото, БЕЗ текста, плашек и логотипа (так у популярных статей
в Дзене; кликабельность делает заголовок):
  public/covers/<slug>.jpg  — 1200×630, картинка статьи и для соцсетей на сайте;
  public/covers/dzen/<slug>.jpg — 1280×720, обложка для Дзена.
Без записи в covers.json — старая текстовая обложка (только запасной вариант, не использовать).

Фото: люди славянской/европейской внешности, как читатели блога (не чернокожие),
яркое, горизонтальное, с ноутбуком/телефоном и понятной эмоцией.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "src" / "content" / "blog"
SRC = ROOT / "covers-src"
OUT = ROOT / "public" / "covers"
OUT_DZEN = ROOT / "public" / "covers" / "dzen"  # лежат на сайте: Дзен забирает обложку по ссылке
LOGO = ROOT / "public" / "logo.png"
FONT_B = "C:/Windows/Fonts/segoeuib.ttf"
FONT_BB = "C:/Windows/Fonts/seguibl.ttf"  # Segoe UI Black, если есть
FONT_R = "C:/Windows/Fonts/segoeuisb.ttf"
W, H = 1200, 630
BG, INK, Y, MUTED = (9, 9, 12), (245, 243, 238), (255, 212, 0), (169, 165, 155)


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(FONT_B, size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fill_crop(im, w, h, focus_x=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = round((im.width - w) * focus_x)
    y = round((im.height - h) * 0.4)
    return im.crop((x, y, x + w, y + h))


def photo_cover(cfg, photo: Path, w: int, h: int, logo: bool = False):
    """Чистое фото без надписей, плашек и логотипа (с 20.12.2026).

    Кликабельность делает заголовок статьи, картинка только привлекает взгляд.
    cfg["focus_x"] (0..1, по умолчанию 0.5) — куда сдвинуть кадр по горизонтали.
    """
    return fill_crop(Image.open(photo).convert("RGB"), w, h, float(cfg.get("focus_x", 0.5)))


def text_cover(title: str, out: Path):
    """Запасная обложка без фото (старый вид)."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for r in range(120, 900, 110):
        d.ellipse((W - 160 - r, -200 - r, W - 160 + r, -200 + r), outline=(40, 36, 14), width=2)
    d.pieslice((W - 160 - 700, -200 - 700, W - 160 + 700, -200 + 700), 95, 125, fill=(38, 33, 8))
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
        f2 = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 34)
        for ln in wrap(d, tail.strip(), f2, W - 160)[:2]:
            d.text((80, y + 14), ln, font=f2, fill=MUTED)
            y += 44
    d.rectangle((80, 92, 150, 98), fill=Y)
    if LOGO.exists():
        lg = Image.open(LOGO).convert("RGBA").resize((56, 56))
        im.paste(lg, (80, H - 100), lg)
    d.text((150, H - 90), "ClientRadar", font=ImageFont.truetype(FONT_B, 30), fill=INK)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)


def main():
    force = "--force" in sys.argv
    cfgs = json.loads((SRC / "covers.json").read_text(encoding="utf-8")) if (SRC / "covers.json").exists() else {}
    OUT.mkdir(parents=True, exist_ok=True)
    OUT_DZEN.mkdir(parents=True, exist_ok=True)
    for md in sorted(BLOG.glob("*.md")):
        slug = md.stem
        out, out_dz = OUT / f"{slug}.png", OUT_DZEN / f"{slug}.jpg"
        out_jpg = OUT / f"{slug}.jpg"
        cfg, photo = cfgs.get(slug), SRC / f"{slug}.jpg"
        if cfg and photo.exists():
            if out_jpg.exists() and out_dz.exists() and not force:
                continue
            photo_cover(cfg, photo, 1200, 630, logo=True).save(out_jpg, quality=86, optimize=True)
            out.unlink(missing_ok=True)  # старая текстовая .png больше не нужна
            photo_cover(cfg, photo, 1280, 720, logo=False).save(out_dz, quality=90)
            print("фото-обложка:", slug)
        elif not out_jpg.exists() and (force or not out.exists()):
            m = re.search(r'^title:\s*"(.*)"\s*$', md.read_text(encoding="utf-8"), re.M)
            if m:
                text_cover(m.group(1), out)
                print("текстовая обложка (нет фото в covers-src):", slug)


if __name__ == "__main__":
    main()
