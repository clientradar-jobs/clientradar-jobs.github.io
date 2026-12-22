"""Графики для статей блога (горизонтальные столбики в стиле сайта).

python scripts/make_charts.py            — все графики из scripts/charts.json
Каждый: {"file","title","accent","sub","note","unit","rows":[[подпись, значение, текст?],...]}
Результат: public/img/blog/<file>.webp (ширина 1400).
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
F = "C:/Windows/Fonts/"
f = lambda n, s: ImageFont.truetype(F + n, s)
BG, INK, Y1, Y2, MUT, DIM = (9, 9, 12), (245, 243, 238), (255, 212, 0), (255, 178, 0), (169, 165, 155), (110, 107, 100)

for c in json.loads((ROOT / "scripts/charts.json").read_text(encoding="utf-8")):
    rows, W = c["rows"], 1400
    H = 200 + len(rows) * 56 + 100
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    t, a = c["title"] + " ", c["accent"]
    size = 42
    while d.textlength(t + a, font=f("seguibl.ttf", size)) > W - 140:
        size -= 1
    big = f("seguibl.ttf", size)
    d.text((68, 66), t, font=big, fill=INK)
    d.text((68 + d.textlength(t, font=big), 66), a, font=big, fill=Y1)
    d.text((68, 132), c["sub"], font=f("segoeui.ttf", 25), fill=MUT)
    lab, val = f("segoeui.ttf", 27), f("segoeuib.ttf", 27)
    x0 = 68 + int(max(d.textlength(r[0], font=lab) for r in rows)) + 40
    txt = [r[2] if len(r) > 2 else f"{r[1]}{c.get('unit', '%')}".replace(".", ",") for r in rows]
    x1 = W - 68 - int(max(d.textlength(s, font=val) for s in txt)) - 40
    mx = max(r[1] for r in rows)
    for i, r in enumerate(rows):
        y = 198 + i * 56
        d.text((68, y + 1), r[0], font=lab, fill=INK)
        w = max(18, round((x1 - x0) * r[1] / mx))
        bar = Image.new("RGB", (w, 40))
        bd = ImageDraw.Draw(bar)
        for x in range(w):
            k = x / w
            bd.line((x, 0, x, 40), fill=tuple(round(p + (q - p) * k) for p, q in zip(Y1, Y2)))
        m = Image.new("L", (w, 40), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, 39), 9, fill=255)
        im.paste(bar, (x0, y), m)
        d.text((W - 68 - d.textlength(txt[i], font=val), y + 1), txt[i], font=val, fill=INK)
    fy = H - 66
    d.text((68, fy), c["note"], font=f("segoeui.ttf", 22), fill=DIM)
    s = "ClientRadar"
    d.text((W - 68 - d.textlength(s, font=f("segoeuib.ttf", 22)), fy), s, font=f("segoeuib.ttf", 22), fill=Y1)
    im.save(ROOT / f"public/img/blog/{c['file']}.webp", quality=88)
    print(c["file"], im.size)
