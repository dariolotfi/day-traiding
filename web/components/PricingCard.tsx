"use client";

import { useState } from "react";
import Link from "next/link";
import type { Plan } from "@/lib/site-config";

// Next.js only inlines NEXT_PUBLIC_ vars when referenced as a static member
// expression, so each price ID is listed explicitly rather than looked up
// dynamically by the env var name stored in the plan config.
const PRICE_IDS: Record<Plan["id"], string | undefined> = {
  starter: undefined,
  pro: process.env.NEXT_PUBLIC_STRIPE_PRICE_PRO,
  elite: process.env.NEXT_PUBLIC_STRIPE_PRICE_ELITE,
};

export default function PricingCard({ plan }: { plan: Plan }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleCheckout() {
    const priceId = PRICE_IDS[plan.id];
    if (!priceId) {
      setError(
        "Payments aren't configured for this plan yet. Set the Stripe price ID env var — see /docs."
      );
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const res = await fetch("/api/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ priceId }),
      });
      const data = await res.json();
      if (!res.ok || !data.url) {
        throw new Error(data.error ?? "Unable to start checkout.");
      }
      window.location.href = data.url;
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setLoading(false);
    }
  }

  const isFree = plan.id === "starter";

  return (
    <div
      className={`card flex flex-col p-8 ${
        plan.highlighted ? "border-edge-emerald/40 bg-edge-emerald/[0.04] ring-1 ring-edge-emerald/30" : ""
      }`}
    >
      {plan.highlighted && (
        <span className="mb-4 inline-flex w-fit items-center rounded-full bg-edge-emerald/15 px-3 py-1 text-xs font-semibold text-edge-emerald">
          Most popular
        </span>
      )}
      <h3 className="text-lg font-semibold text-white">{plan.name}</h3>
      <p className="mt-2 text-sm text-slate-400">{plan.description}</p>

      <div className="mt-6 flex items-baseline gap-1">
        <span className="text-4xl font-bold tracking-tight text-white">{plan.price}</span>
        <span className="text-sm text-slate-400">{plan.period}</span>
      </div>

      <ul className="mt-8 space-y-3 text-sm text-slate-300">
        {plan.features.map((f) => (
          <li key={f} className="flex gap-2">
            <svg viewBox="0 0 20 20" fill="none" className="mt-0.5 h-4 w-4 shrink-0 text-edge-emerald">
              <path d="M4 10.5L8 14.5L16 5.5" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            {f}
          </li>
        ))}
      </ul>

      <div className="mt-8">
        {isFree ? (
          <Link href="/docs" className={plan.highlighted ? "btn-primary w-full" : "btn-secondary w-full"}>
            {plan.cta}
          </Link>
        ) : (
          <button
            onClick={handleCheckout}
            disabled={loading}
            className={`w-full ${plan.highlighted ? "btn-primary" : "btn-secondary"} disabled:opacity-60`}
          >
            {loading ? "Redirecting…" : plan.cta}
          </button>
        )}
        {error && <p className="mt-3 text-xs text-edge-rose">{error}</p>}
      </div>
    </div>
  );
}
