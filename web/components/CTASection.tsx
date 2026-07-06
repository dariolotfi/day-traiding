import Link from "next/link";

export default function CTASection() {
  return (
    <section className="py-24">
      <div className="container-page">
        <div className="card flex flex-col items-start gap-6 overflow-hidden p-10 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-bold tracking-tight text-white">
              Ready to stop guessing on entries?
            </h2>
            <p className="mt-2 max-w-lg text-slate-400">
              Get the strategy file, run your own backtest, and paper trade it free —
              upgrade whenever you&apos;re ready to automate.
            </p>
          </div>
          <Link href="/pricing" className="btn-primary shrink-0">
            See pricing
          </Link>
        </div>
      </div>
    </section>
  );
}
