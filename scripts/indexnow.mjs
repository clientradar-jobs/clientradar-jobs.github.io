// Отправляет в IndexNow (Яндекс, Bing) адреса статей, опубликованных за последние 2 дня, и главные страницы.
import { readdirSync, readFileSync } from "node:fs";

const SITE = "https://clientradar-jobs.github.io";
const key = readdirSync("public").find((f) => /^[0-9a-f]{32}\.txt$/.test(f))?.replace(".txt", "");
if (!key) { console.log("Нет ключа IndexNow в public/"); process.exit(0); }

const now = Date.now();
const urls = [`${SITE}/`, `${SITE}/blog/`];
for (const f of readdirSync("src/content/blog")) {
  if (!f.endsWith(".md")) continue;
  const m = readFileSync(`src/content/blog/${f}`, "utf8").match(/^date:\s*["']?(\d{4}-\d{2}-\d{2})/m);
  if (!m) continue;
  const age = now - Date.parse(m[1]);
  if (age >= 0 && age < 2 * 864e5) urls.push(`${SITE}/blog/${f.replace(/\.md$/, "")}/`);
}

for (const host of ["https://yandex.com/indexnow", "https://api.indexnow.org/indexnow"]) {
  try {
    const r = await fetch(host, {
      method: "POST",
      headers: { "Content-Type": "application/json; charset=utf-8" },
      body: JSON.stringify({ host: new URL(SITE).host, key, keyLocation: `${SITE}/${key}.txt`, urlList: urls }),
    });
    console.log(host, r.status, urls.length, "url");
  } catch (e) {
    console.log(host, "ошибка", e.message);
  }
}
