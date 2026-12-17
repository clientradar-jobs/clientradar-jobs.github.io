import stats from "./stats.json";

export const SITE_URL = "https://clientradar-jobs.github.io";
export const SITE_NAME = "ClientRadar";
export const BOT_URL = "https://t.me/clientradar_jobs_bot";
export const BOT_HANDLE = "@clientradar_jobs_bot";
export const TRIAL = "48 часов бесплатно, без привязки карты";
export const PLANS = [
  { label: "2 недели", stars: 150, rub: 199 },
  { label: "1 месяц", stars: 250, rub: 399, featured: true },
  { label: "3 месяца", stars: 600, rub: 899 },
];
export const STATS = stats as {
  updated: string;
  vacancies30: number;
  perDay: number;
  contactShare: number;
  sources: number;
  niches: number;
  perNiche30: Record<string, number>;
  recent: Record<string, { title: string; salary: string | null; date: string }[]>;
};

/** Статьи с датой в будущем не публикуются — так работает очередь ежедневных статей.
 *  PREVIEW_ALL=1 npm run build — собрать вместе с очередью, только для проверки. */
export const isPublished = (p: { data: { date: Date; draft: boolean } }) =>
  !p.data.draft && (process.env.PREVIEW_ALL === "1" || p.data.date.getTime() <= Date.now());

export const fmt = (n: number) => n.toLocaleString("ru-RU");
export const fmtDate = (d: Date) =>
  d.toLocaleDateString("ru-RU", { day: "numeric", month: "long", year: "numeric" });
