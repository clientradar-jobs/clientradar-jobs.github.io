# Сайт ClientRadar

https://clientradar-jobs.github.io/ — сайт на Astro, публикуется на GitHub Pages через GitHub Actions.

## Как устроено
- `src/pages/` — страницы: главная, `/vacancies/<ниша>/` (22 ниши), `/niches/`, `/how-it-works/`, `/sources/`, `/blog/`.
- `src/content/blog/*.md` — статьи блога. Имя файла становится адресом: `gde-iskat-zakazy-na-frilanse.md` → `/blog/gde-iskat-zakazy-na-frilanse/`.
- `src/data/niches.ts` — тексты ниш. `src/data/stats.json` — живые цифры из парсера.
- `rss.xml`, `sitemap-index.xml`, `robots.txt`, `llms.txt` собираются автоматически.

## Ежедневные статьи (очередь)
1. Статьи пишутся заранее, у каждой в шапке стоит `date: 2026-12-20`.
2. Каждый день в 07:00 (Минск/Москва) GitHub сам пересобирает сайт. Статьи с датой «сегодня или раньше» появляются на сайте, будущие ждут своего дня.
3. После публикации Яндекс и Bing получают уведомление через IndexNow.

Новая заготовка статьи: `npm run new-post -- "Заголовок" 2026-12-20`. Темы — в `content-plan.md`.

## Обновить цифры из парсера
```
npm run stats      # читает ../data/parser.db только на чтение и пишет src/data/stats.json
```
После этого закоммитьте и запушьте — сайт пересоберётся.

## Локально
```
npm install
npm run dev        # http://localhost:4321
npm run build      # готовый сайт в dist/
```
