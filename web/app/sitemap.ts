import type { MetadataRoute } from "next";
import { site } from "@/lib/site-config";
import { posts } from "@/lib/posts";

export default function sitemap(): MetadataRoute.Sitemap {
  const base = `https://${site.domain}`;

  const staticRoutes = [
    "",
    "/pricing",
    "/docs",
    "/faq",
    "/blog",
    "/legal/risk-disclosure",
    "/legal/terms",
    "/legal/privacy",
  ].map((route) => ({
    url: `${base}${route}`,
    lastModified: new Date(),
  }));

  const postRoutes = posts.map((post) => ({
    url: `${base}/blog/${post.slug}`,
    lastModified: new Date(post.date),
  }));

  return [...staticRoutes, ...postRoutes];
}
