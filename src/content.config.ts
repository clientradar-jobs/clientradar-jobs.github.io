import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

const blog = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/blog" }),
  schema: z.object({
    title: z.string(),
    description: z.string().max(200),
    /** Дата публикации. Статья с будущей датой не попадёт на сайт до этого дня. */
    date: z.coerce.date(),
    updated: z.coerce.date().optional(),
    /** Ключевой запрос, под который написана статья */
    keyword: z.string().optional(),
    /** url ниши из src/data/niches.ts — для перелинковки */
    niche: z.string().optional(),
    /** Короткий ответ (2–3 предложения) — показывается вверху статьи, его цитируют нейросети */
    summary: z.string(),
    faq: z.array(z.object({ q: z.string(), a: z.string() })).default([]),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { blog };
