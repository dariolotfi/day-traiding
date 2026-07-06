import Link from "next/link";
import { site } from "@/lib/site-config";
import WaitlistForm from "./WaitlistForm";

export default function Footer() {
  return (
    <footer className="border-t border-white/10 bg-ink-950">
      <div className="container-page grid gap-10 py-14 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <div className="font-bold tracking-tight text-white">{site.name}</div>
          <p className="mt-3 max-w-xs text-sm leading-6 text-slate-400">
            {site.description}
          </p>
        </div>

        <div>
          <div className="text-sm font-semibold text-white">Product</div>
          <ul className="mt-3 space-y-2 text-sm text-slate-400">
            <li><Link href="/#features" className="hover:text-white">Features</Link></li>
            <li><Link href="/pricing" className="hover:text-white">Pricing</Link></li>
            <li><Link href="/docs" className="hover:text-white">Docs</Link></li>
            <li><Link href="/blog" className="hover:text-white">Insights</Link></li>
          </ul>
        </div>

        <div>
          <div className="text-sm font-semibold text-white">Company</div>
          <ul className="mt-3 space-y-2 text-sm text-slate-400">
            <li><Link href="/faq" className="hover:text-white">FAQ</Link></li>
            <li><Link href="/legal/risk-disclosure" className="hover:text-white">Risk Disclosure</Link></li>
            <li><Link href="/legal/terms" className="hover:text-white">Terms</Link></li>
            <li><Link href="/legal/privacy" className="hover:text-white">Privacy</Link></li>
          </ul>
        </div>

        <div>
          <div className="text-sm font-semibold text-white">Get updates</div>
          <p className="mt-3 text-sm text-slate-400">
            Occasional notes on the strategy and market structure. No spam.
          </p>
          <WaitlistForm />
        </div>
      </div>

      <div className="border-t border-white/10 py-6">
        <div className="container-page flex flex-col gap-2 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>&copy; {new Date().getFullYear()} {site.name}. All rights reserved.</p>
          <p className="max-w-2xl sm:text-right">
            Educational software only, not financial advice. Trading involves substantial risk of loss.
            Backtested and simulated results do not guarantee future performance.
          </p>
        </div>
      </div>
    </footer>
  );
}
