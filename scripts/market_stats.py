"""Рыночная статистика для статей блога: бюджеты по нишам и время публикации вакансий.

Запуск из папки сайта:  python scripts/market_stats.py ../data/parser.db [дней=60]
База открывается только на чтение. Печатает таблицы, которые можно вставлять в статьи.
"""
import re
import sqlite3
import sys
from datetime import datetime, timedelta

db = sys.argv[1] if len(sys.argv) > 1 else "../data/parser.db"
days = int(sys.argv[2]) if len(sys.argv) > 2 else 60
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)


def parse_rub(s):
    if not s:
        return None
    t = s.lower().replace("\xa0", " ")
    if re.search(r"\$|usd|€|eur|usdt|долл", t):
        return None
    m = re.search(r"(\d[\d\s.,]*)\s*(к|k|тыс|т\.р)?", t)
    if not m:
        return None
    n = re.sub(r"\s", "", m.group(1)).replace(",", ".").rstrip(".")
    try:
        x = float(n)
    except ValueError:
        return None
    if n.count(".") > 1 or ("." in n and len(n.split(".")[-1]) == 3):
        x = float(n.replace(".", ""))
    if m.group(2):
        x *= 1000
    return x if 100 <= x <= 1_000_000 else None


rows = c.execute(
    f"""SELECT cat.slug, cat.name, v.salary FROM vacancies v
        JOIN vacancy_categories vc ON vc.vacancy_id = v.id
        JOIN categories cat ON cat.id = vc.category_id
        WHERE v.parsed_at >= datetime('now','-{days} day')"""
).fetchall()
tot, withs, vals, names = {}, {}, {}, {}
for slug, name, s in rows:
    names[slug] = name
    tot[slug] = tot.get(slug, 0) + 1
    if s:
        withs[slug] = withs.get(slug, 0) + 1
    x = parse_rub(s)
    if x:
        vals.setdefault(slug, []).append(x)

total = c.execute(f"SELECT count(*) FROM vacancies WHERE parsed_at >= datetime('now','-{days} day')").fetchone()[0]
print(f"# Бюджеты по нишам за {days} дней (всего вакансий: {total})")
print("| Ниша | Вакансий | С бюджетом | 25% ниже | Медиана | 25% выше |")
for k in sorted(tot, key=lambda k: -tot[k]):
    v = sorted(vals.get(k, []))
    if len(v) < 10:
        continue
    q = lambda p: f"{int(v[int(p * (len(v) - 1))]):,}".replace(",", " ") + " ₽"
    print(f"| {names[k]} | {tot[k]} | {100 * withs.get(k, 0) // tot[k]}% | {q(.25)} | {q(.5)} | {q(.75)} |")

h, wd = [0] * 24, [0] * 7
for (p,) in c.execute(f"SELECT coalesce(published_at, parsed_at) FROM vacancies WHERE parsed_at >= datetime('now','-{days} day')"):
    try:
        d = datetime.fromisoformat(p.replace("Z", "+00:00")) + timedelta(hours=3)  # МСК
    except Exception:
        continue
    h[d.hour] += 1
    wd[d.weekday()] += 1
t = sum(h) or 1
print("\n# Доля вакансий по часам (МСК)")
print(", ".join(f"{i}:00 — {100 * x / t:.1f}%" for i, x in enumerate(h) if x / t > 0.02))
print("\n# По дням недели (пн..вс)")
print(", ".join(f"{100 * x / t:.1f}%" for x in wd))
