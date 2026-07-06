import type { Metadata } from "next";
import Link from "next/link";
import { posts } from "@/lib/posts";

export const metadata: Metadata = {
  title: "Insights",
  description: "Notes on strategy design, risk management, and market structure.",
};

export default function BlogIndexPage() {
  return (
    <section className="py-20">
      <div className="container-page max-w-3xl">
        <h1 className="text-4xl font-bold tracking-tight text-white">Insights</h1>
        <p className="mt-4 text-lg text-slate-400">
          Notes on strategy design, risk management, and market structure.
        </p>

        <div className="mt-12 divide-y divide-white/10 border-t border-white/10">
          {posts.map((post) => (
            <Link
              key={post.slug}
              href={`/blog/${post.slug}`}
              className="block py-8 transition hover:bg-white/[0.02]"
            >
              <p className="text-xs uppercase tracking-wide text-slate-500">
                {post.date} &middot; {post.readTime}
              </p>
              <h2 className="mt-2 text-xl font-semibold text-white">{post.title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">{post.description}</p>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}
