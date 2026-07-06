const stats = [
  { value: "2.0x", label: "Default reward:risk target" },
  { value: "1.5x", label: "Stop distance (ATR multiple)" },
  { value: "0.25%", label: "Minimum expected move to trade" },
  { value: "09:30–15:45", label: "Default trading window (flat by 16:00)" },
];

export default function StatsBand() {
  return (
    <section className="border-b border-white/10 bg-white/[0.02] py-16">
      <div className="container-page">
        <div className="flex flex-wrap items-baseline justify-between gap-4">
          <h2 className="text-xl font-semibold text-white">How the engine is tuned by default</h2>
          <p className="text-xs text-slate-500">
            Every value is a configurable input — verify performance yourself in Strategy Tester.
          </p>
        </div>
        <div className="mt-8 grid grid-cols-2 gap-8 sm:grid-cols-4">
          {stats.map((s) => (
            <div key={s.label}>
              <div className="font-mono text-3xl font-bold text-white">{s.value}</div>
              <div className="mt-1 text-sm text-slate-400">{s.label}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
