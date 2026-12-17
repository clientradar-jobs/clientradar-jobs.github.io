import { SITE_URL } from "../data/site";
// Поисковики и ИИ-поисковики приглашены явно: сайт должен попадать в ответы нейросетей.
const bots = ["Googlebot", "Yandex", "YandexBot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "YandexGPT"];
export const GET = () =>
  new Response(
    [
      ...bots.flatMap((b) => [`User-agent: ${b}`, "Allow: /", ""]),
      "User-agent: *", "Allow: /", "Disallow: /404", "",
      `Sitemap: ${SITE_URL}/sitemap-index.xml`, "",
    ].join("\n"),
    { headers: { "Content-Type": "text/plain; charset=utf-8" } },
  );
