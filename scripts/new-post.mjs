// Создаёт заготовку статьи: npm run new-post -- "Заголовок статьи" 2026-12-20
import { writeFileSync, existsSync } from "node:fs";

const [title = "Новая статья", date = new Date().toISOString().slice(0, 10)] = process.argv.slice(2);
const map = { а:"a",б:"b",в:"v",г:"g",д:"d",е:"e",ё:"yo",ж:"zh",з:"z",и:"i",й:"y",к:"k",л:"l",м:"m",н:"n",о:"o",п:"p",р:"r",с:"s",т:"t",у:"u",ф:"f",х:"h",ц:"ts",ч:"ch",ш:"sh",щ:"sch",ъ:"",ы:"y",ь:"",э:"e",ю:"yu",я:"ya" };
const slug = title.toLowerCase().split("").map((c) => map[c] ?? c).join("").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 70);
const file = `src/content/blog/${slug}.md`;
if (existsSync(file)) { console.error("Уже есть:", file); process.exit(1); }
writeFileSync(file, `---
title: "${title}"
description: ""
date: ${date}
keyword: ""
niche: ""
summary: ""
tags: []
faq: []
---

Текст статьи…
`);
console.log("Создано:", file);
