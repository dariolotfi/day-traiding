import { features } from "@/lib/site-config";

export default function FeatureGrid() {
  return (
    <section id="features" className="border-b border-white/10 py-24">
      <div className="container-page">
        <div className="max-w-2xl">
          <h2 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
            Every filter exists to reject bad trades.
          </h2>
          <p className="mt-4 text-lg text-slate-400">
            Most strategies fail from taking too many low-quality setups. AlphaForge is
            built around saying no — trading less often, and only when the odds line up.
          </p>
        </div>

        <div className="mt-14 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <div key={f.title} className="card p-6">
              <h3 className="font-semibold text-white">{f.title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-400">{f.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
