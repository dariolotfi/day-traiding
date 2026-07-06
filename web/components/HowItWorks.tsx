import { howItWorks } from "@/lib/site-config";

export default function HowItWorks() {
  return (
    <section className="border-b border-white/10 py-24">
      <div className="container-page">
        <h2 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
          From subscribe to automated in four steps.
        </h2>

        <div className="mt-14 grid gap-8 md:grid-cols-2 lg:grid-cols-4">
          {howItWorks.map((s) => (
            <div key={s.step} className="relative">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-edge-emerald/15 font-mono text-sm font-bold text-edge-emerald">
                {s.step}
              </div>
              <h3 className="mt-4 font-semibold text-white">{s.title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-400">{s.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
