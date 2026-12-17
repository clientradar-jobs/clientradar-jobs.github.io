// @ts-check
import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";

export const SITE = "https://clientradar-jobs.github.io";

export default defineConfig({
  site: SITE,
  trailingSlash: "always",
  build: { format: "directory", inlineStylesheets: "always" },
  integrations: [
    sitemap({
      filter: (page) => !page.includes("/404"),
      changefreq: "weekly",
      lastmod: new Date(),
    }),
  ],
});
