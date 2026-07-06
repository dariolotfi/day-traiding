import type { Metadata } from "next";
import { faqs } from "@/lib/site-config";

export const metadata: Metadata = {
  title: "FAQ",
  description: "Frequently asked questions about AlphaForge.",
};

export default function FaqPage() {
  return (
    <section className="py-20">
      <div className="container-page max-w-3xl">
        <h1 className="text-4xl font-bold tracking-tight text-white">
          Frequently asked questions
        </h1>

        <div className="mt-12 divide-y divide-white/10 border-t border-white/10">
          {faqs.map((f) => (
            <div key={f.q} className="py-6">
              <h2 className="font-semibold text-white">{f.q}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">{f.a}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
