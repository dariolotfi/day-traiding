import type { Metadata } from "next";
import PricingCard from "@/components/PricingCard";
import { plans } from "@/lib/site-config";

export const metadata: Metadata = {
  title: "Pricing",
  description: "Simple, transparent pricing for the AlphaForge day-trading strategy.",
};

export default function PricingPage() {
  return (
    <section className="py-20">
      <div className="container-page">
        <div className="mx-auto max-w-2xl text-center">
          <h1 className="text-4xl font-bold tracking-tight text-white">
            Simple pricing. Cancel anytime.
          </h1>
          <p className="mt-4 text-lg text-slate-400">
            Start free on paper trading. Upgrade when you&apos;re ready to automate alerts
            across more symbols.
          </p>
        </div>

        <div className="mt-16 grid gap-8 lg:grid-cols-3">
          {plans.map((plan) => (
            <PricingCard key={plan.id} plan={plan} />
          ))}
        </div>

        <p className="mx-auto mt-12 max-w-2xl text-center text-sm text-slate-500">
          Prices in USD, billed monthly. All plans are educational software licenses,
          not investment advice or a managed trading service — see our{" "}
          <a href="/legal/risk-disclosure" className="underline underline-offset-2 hover:text-slate-300">
            risk disclosure
          </a>{" "}
          and{" "}
          <a href="/legal/terms" className="underline underline-offset-2 hover:text-slate-300">
            terms
          </a>
          .
        </p>
      </div>
    </section>
  );
}
