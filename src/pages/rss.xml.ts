import rss from "@astrojs/rss";
import { getCollection } from "astro:content";
import type { APIContext } from "astro";
import { isPublished } from "../data/site";

export async function GET(context: APIContext) {
  const posts = (await getCollection("blog", isPublished)).sort((a, b) => +b.data.date - +a.data.date);
  return rss({
    title: "ClientRadar — блог о фрилансе и удалённой работе",
    description: "Как находить заказы, первых клиентов и удалённую работу. Новая статья каждый день.",
    site: context.site!,
    items: posts.map((p) => ({
      title: p.data.title,
      description: p.data.description,
      pubDate: p.data.date,
      link: `/blog/${p.id}/`,
      categories: p.data.tags,
    })),
    customData: "<language>ru</language>",
  });
}
