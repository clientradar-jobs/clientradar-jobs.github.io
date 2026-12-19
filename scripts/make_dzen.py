"""Полная версия статьи блога для Дзена.

python scripts/make_dzen.py <slug> <дата Дзена ГГГГ-ММ-ДД> "<заголовок для Дзена>" "<вступление>" "<финальная фраза; {bot} — место ссылки на бота>"

Берёт src/content/blog/<slug>.md целиком: разделы, таблицы (в списки), картинки
(метка <!-- img: путь --> — их загружают в Студии), FAQ. Первый абзац сайта
заменяется своим вступлением без ClientRadar. Строки «полная версия на сайте» нет:
статья самодостаточная и в конце ведёт в бота.
Результат: dzen/<дата>-<slug>.html
"""
import html
import re
import sys
from pathlib import Path

BOT = "https://t.me/clientradar_jobs_bot"
ROOT = Path(__file__).resolve().parent.parent


def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)

    def link(m):
        text, url = m.group(1), m.group(2)
        if url == "/":
            return f'<a href="{BOT}">{text}</a>'
        if url.startswith("/"):
            if text.rstrip().endswith("→"):
                return ""  # «Вакансии ниши →» ведут на сайт — в Дзене не нужны
            return text  # внутренние страницы сайта в Дзене не нужны
        return f'<a href="{url}">{text}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def lc(v: str) -> str:
    """Строчная первая буква у обычного слова («Низкий» → «низкий»), аббревиатуры не трогаем."""
    if v and "А" <= v[0] <= "Я" and not (len(v) > 1 and v[1].isupper()):
        return v[0].lower() + v[1:]
    return v


def table_to_list(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], [r for r in cells[2:]]
    items = []
    for r in body:
        first = f"<b>{inline(r[0])}</b>"
        rest = "; ".join(
            f"{inline(h).lower()} — {inline(lc(v))}" if h else inline(v)
            for h, v in zip(head[1:], r[1:]) if v
        )
        items.append(f"<li>{first}: {rest}</li>" if rest else f"<li>{first}</li>")
    return "<ul>" + "".join(items) + "</ul>"


def body_to_html(md: str) -> str:
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("<figure"):
            src = re.search(r'src="([^"]+)"', ln)
            cap = re.search(r"<figcaption>(.*?)</figcaption>", ln)
            if src:
                out.append(f"<!-- img: public{src.group(1)} | {cap.group(1) if cap else ''} -->")
            i += 1
            continue
        m = re.match(r"^(#{2,3})\s+(.*)", ln)
        if m:
            tag = "h2" if len(m.group(1)) == 2 else "h3"
            out.append(f"<{tag}>{inline(m.group(2))}</{tag}>")
            i += 1
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table_to_list(rows))
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s", ln):
            ordered = bool(re.match(r"^\s*\d+\.", ln))
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s", lines[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            lis = [inline(x) for x in items]
            lis = [x for x in lis if re.sub(r"[\s·]", "", x)]
            if lis:
                out.append(f"<{tag}>" + "".join(f"<li>{x}</li>" for x in lis) + f"</{tag}>")
            continue
        if ln.startswith(">"):
            out.append(f"<blockquote>{inline(ln.lstrip('> '))}</blockquote>")
            i += 1
            continue
        para = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||<figure|\s*([-*]|\d+\.)\s|>)", lines[i]):
            para.append(lines[i].rstrip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def parse_faq(front: str):
    faq = []
    for q, a in re.findall(r'-\s*q:\s*"(.*?)"\s*\n\s*a:\s*"(.*?)"', front, re.S):
        faq.append((q, a))
    return faq


def split_long(p_html: str, limit: int = 320) -> str:
    """Длинный абзац (> limit знаков без тегов) делим по предложениям: в Дзене читают с телефона."""
    inner = p_html[3:-4]
    if len(re.sub(r"<[^>]+>", "", inner)) <= limit or "<a " in inner and inner.count("<a ") > 1:
        return p_html
    sents = re.split(r"(?<=[.!?»])\s+(?=[А-ЯЁA-Z«])", inner)
    out, cur = [], ""
    for s_ in sents:
        if cur and len(re.sub(r"<[^>]+>", "", cur + " " + s_)) > limit * 0.6:
            out.append(cur)
            cur = s_
        else:
            cur = (cur + " " + s_).strip()
    if cur:
        out.append(cur)
    return "\n".join(f"<p>{x}</p>" for x in out)


def polish(html_text: str) -> str:
    """Правила дочитывания Дзена (см. навык clientradar-blog, раздел «Дзен: клики и дочитывания»):
    без блока FAQ (он повторяет статью, и до конца не доходят), методика — одной строкой
    в самом конце перед ссылкой на бота, длинные абзацы порезаны, сноски «*» — обычным текстом."""
    lines = html_text.strip().split("\n")
    bot = lines[-1]
    body = "\n".join(lines[:-1])
    body = re.sub(r"<h2>Частые вопросы</h2>.*$", "", body, flags=re.S).rstrip()
    meth = re.findall(r"^<p><i>Методика.*?</p>$", body, flags=re.M)
    body = re.sub(r"^<p><i>Методика.*?</p>\n?", "", body, flags=re.M)
    body = re.sub(r"<p>\\?\*\s*", "<p>", body)
    body = re.sub(r"<p>.*?</p>", lambda m: split_long(m.group(0)), body)
    return "\n".join([body, *meth, bot]) + "\n"


def main():
    if sys.argv[1] == "--polish":  # python scripts/make_dzen.py --polish dzen/<файл>.html …
        for f in sys.argv[2:]:
            p = Path(f)
            p.write_text(polish(p.read_text(encoding="utf-8")), encoding="utf-8")
            print("отполировано:", p.name)
        return
    slug, date, title, intro, outro = sys.argv[1:6]
    text = (ROOT / "src/content/blog" / f"{slug}.md").read_text(encoding="utf-8")
    _, front, body = text.split("---", 2)
    # убрать вступление сайта (всё до первого H2)
    body = body[body.index("\n## "):]
    parts = [
        f"<!-- title: {title} -->",
        f"<!-- cover: {slug} -->",
        f"<p>{inline(intro)}</p>",
        body_to_html(body),
    ]
    faq = parse_faq(front) if "--faq" in sys.argv else []  # в Дзене FAQ по умолчанию не нужен
    if faq:
        parts.append("<h2>Частые вопросы</h2>")
        for q, a in faq:
            parts.append(f"<p><b>{inline(q)}</b></p>\n<p>{inline(a)}</p>")
    parts.append("<p>" + inline(outro).replace("{bot}", f'<a href="{BOT}">бот ClientRadar</a>') + "</p>")
    out = ROOT / "dzen" / f"{date}-{slug}.html"
    out.write_text(polish("\n".join(parts)), encoding="utf-8")
    words = len(re.sub(r"<[^>]+>", " ", "\n".join(parts)).split())
    print(f"{out.name}: {words} слов")


if __name__ == "__main__":
    main()
