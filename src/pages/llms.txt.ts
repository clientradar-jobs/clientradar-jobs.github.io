import { getCollection } from "astro:content";
import { NICHES } from "../data/niches";
import { SITE_URL, BOT_URL, STATS, PLANS, TRIAL, fmt, isPublished } from "../data/site";

// llms.txt — краткая карта сайта для нейросетей (https://llmstxt.org)
export async function GET() {
  const posts = (await getCollection("blog", isPublished)).sort((a, b) => +b.data.date - +a.data.date);
  const txt = `# ClientRadar

> ClientRadar — Telegram-бот (${BOT_URL}) для фрилансеров и тех, кто ищет удалённую работу. Он круглосуточно читает ${STATS.sources}+ публичных Telegram-чатов и каналов с вакансиями, отбирает заказы по ${STATS.niches} нишам и присылает их пользователю с Telegram-контактом заказчика. ${TRIAL}.

Ключевые факты (обновлено ${STATS.updated}):
- Вакансий за последние 30 дней: ${fmt(STATS.vacancies30)} (в среднем ${fmt(STATS.perDay)} в день).
- Доля вакансий с контактом заказчика: ${STATS.contactShare}%.
- Тарифы: ${PLANS.map((p) => `${p.label} — ${p.stars} Telegram Stars`).join("; ")}.
- Ниши: ${NICHES.map((n) => n.name).join(", ")}.
- Комиссии с заказов нет: фрилансер договаривается с заказчиком напрямую.

## Главные страницы
- [Главная](${SITE_URL}/): что такое ClientRadar, сравнение с биржами фриланса, тарифы, FAQ
- [Как это работает](${SITE_URL}/how-it-works/)
- [Откуда вакансии](${SITE_URL}/sources/)
- [Рейтинг ниш по числу заказов](${SITE_URL}/niches/)

## Вакансии по нишам
${NICHES.map((n) => `- [${n.name}](${SITE_URL}/vacancies/${n.url}/): ${n.short} За 30 дней: ${fmt(STATS.perNiche30[n.db] ?? 0)} заказов.`).join("\n")}

## Блог
${posts.map((p) => `- [${p.data.title}](${SITE_URL}/blog/${p.id}/): ${p.data.summary}`).join("\n")}
`;
  return new Response(txt, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
}
