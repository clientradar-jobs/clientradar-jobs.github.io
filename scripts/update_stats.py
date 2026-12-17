"""Обновляет src/data/stats.json реальными цифрами из базы парсера ClientRadar.

Запуск (из папки сайта):
    python scripts/update_stats.py ../data/parser.db

База открывается только на чтение — парсеру это не мешает.
На сайт попадают только должность, бюджет и ниша. Контакты, тексты и названия чатов не попадают никогда.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "data" / "stats.json"

EMOJI = re.compile(r"[\U0001F000-\U0001FAFF☀-➿️‍]")
STOP = {"привет", "вакансия", "заказы", "заказ", "новый заказ", "работа", "продюсирование", "специалист", "человек"}
BAD = re.compile(r"@|https?://|t\.me|\+?\d[\d\s\-()]{7,}|vk\.com|wa\.me", re.I)


def clean_title(raw: str | None) -> str | None:
    if not raw:
        return None
    t = EMOJI.sub("", raw)
    t = t.split("|")[0]
    t = re.sub(r"«[^»]*»|\"[^\"]*\"", "", t)       # названия компаний в кавычках
    t = re.sub(r"#\s*", "", t)
    t = re.sub(r"^(срочно\s+)?(вакансия|ищем|ищу|требуется|требуются|нужен|нужна|нужны)\s*[:\-—]?\s*", "", t, flags=re.I)
    t = re.sub(r"^.{0,30}?\s+ищ(ет|ут)\s+", "", t, flags=re.I)  # «Студия X ищет …»
    t = re.sub(r"\s+в\s+(компанию|агентство|студию)?\s*[A-ZА-ЯЁ][^\s]*(\s.*)?$", "", t)  # «… в Centicore»
    t = re.sub(r"\([^)]*\)", "", t)
    t = re.sub(r"\s+", " ", t).strip(" .:;,-—")
    if not (4 <= len(t) <= 48) or BAD.search(t) or t.endswith(("?", "!")):
        return None
    low = t.lower()
    if low in STOP or re.search(r"\s(для|в|на|с|по|и)$", low) or re.match(r"^\d", low):
        return None
    if t.isupper():
        t = t.capitalize()
    return t[0].upper() + t[1:]


def clean_salary(raw: str | None) -> str | None:
    if not raw:
        return None
    s = re.sub(r"\s+", " ", raw).strip()
    if len(s) > 22 or BAD.search(s) or not re.search(r"\d", s):
        return None
    s = re.sub(r"\s*(руб(лей|\.)?|р\.)$", " ₽", s, flags=re.I)
    return s


def main(db_path: str) -> None:
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    q = lambda sql, *a: con.execute(sql, a).fetchall()

    total30 = q("SELECT count(*) n FROM vacancies WHERE parsed_at >= datetime('now','-30 day')")[0]["n"]
    contact = q(
        "SELECT avg(telegram_contact_present) r FROM vacancies WHERE parsed_at >= datetime('now','-30 day')"
    )[0]["r"] or 0
    sources = q("SELECT count(*) n FROM sources WHERE is_active=1")[0]["n"]
    niches = q("SELECT count(*) n FROM categories WHERE is_active=1")[0]["n"]

    per_niche = {
        r["slug"]: r["n"]
        for r in q(
            """SELECT c.slug, count(*) n FROM vacancy_categories vc
               JOIN categories c ON c.id = vc.category_id
               JOIN vacancies v ON v.id = vc.vacancy_id
               WHERE v.parsed_at >= datetime('now','-30 day') GROUP BY c.slug"""
        )
    }

    rows = q(
        """SELECT v.id, v.job_title, v.salary, v.parsed_at, c.slug,
                  (SELECT count(*) FROM vacancy_categories x WHERE x.vacancy_id = v.id) AS ncat
           FROM vacancies v
           JOIN vacancy_categories vc ON vc.vacancy_id = v.id
           JOIN categories c ON c.id = vc.category_id
           WHERE v.parsed_at >= datetime('now','-14 day') AND v.telegram_contact_present = 1
           ORDER BY (ncat > 1), v.id DESC LIMIT 8000"""
    )
    recent: dict[str, list[dict]] = {}
    seen: set[tuple[str, str]] = set()
    for r in rows:
        title = clean_title(r["job_title"])
        if not title:
            continue
        key = (r["slug"], title.lower())
        if key in seen:
            continue
        seen.add(key)
        bucket = recent.setdefault(r["slug"], [])
        if len(bucket) < 8:
            bucket.append({"title": title, "salary": clean_salary(r["salary"]), "date": r["parsed_at"][:10]})

    stats = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "vacancies30": total30,
        "perDay": round(total30 / 30),
        "contactShare": round(contact * 100),
        "sources": sources,
        "niches": niches,
        "perNiche30": per_niche,
        "recent": recent,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"stats.json: {total30} вакансий за 30 дней, {sources} источников, {niches} ниш")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT.parent / "data" / "parser.db"))
