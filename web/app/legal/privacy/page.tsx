import type { Metadata } from "next";
import { site } from "@/lib/site-config";

export const metadata: Metadata = {
  title: "Privacy Policy",
  description: "Privacy Policy for AlphaForge.",
};

export default function PrivacyPage() {
  return (
    <section className="py-20">
      <div className="container-page max-w-3xl">
        <div className="prose-invert-custom">
          <h1>Privacy Policy</h1>
          <p className="text-sm text-slate-500">Last updated: {new Date().getFullYear()}</p>

          <p>
            This Privacy Policy explains what information {site.name} collects, how we
            use it, and the choices you have.
          </p>

          <h2>Information we collect</h2>
          <ul>
            <li>
              <strong>Account &amp; billing information</strong> — your email address and,
              when you subscribe to a paid plan, billing details processed directly by
              our payment processor (Stripe). We do not store your full card number.
            </li>
            <li>
              <strong>Contact form / waitlist submissions</strong> — the email address and
              any message you submit through forms on this site.
            </li>
            <li>
              <strong>Usage data</strong> — basic, aggregated analytics about how the site
              is used, such as pages visited, to help us improve it.
            </li>
          </ul>
          <p>
            We do not have access to your TradingView account, broker credentials, or
            live trading activity — the strategy runs entirely within your own
            TradingView account and, if you choose to automate it, your own broker or
            automation bridge.
          </p>

          <h2>How we use information</h2>
          <ul>
            <li>To provide and maintain the Service, including processing payments and delivering strategy files.</li>
            <li>To respond to support requests.</li>
            <li>To send account, billing, and — if you opt in — product update emails.</li>
            <li>To improve the Service and this website.</li>
          </ul>

          <h2>Sharing</h2>
          <p>
            We share information with service providers who help us operate the Service
            (for example, our payment processor and email delivery provider), and only to
            the extent needed for them to perform those services. We do not sell your
            personal information.
          </p>

          <h2>Data retention</h2>
          <p>
            We retain account and billing information for as long as needed to provide
            the Service and to meet legal, tax, and accounting obligations. You can
            request deletion of your account data by contacting us, subject to those
            obligations.
          </p>

          <h2>Your choices</h2>
          <p>
            You can unsubscribe from marketing emails at any time using the link in those
            emails. You can request a copy of, or the deletion of, your personal data by
            contacting us.
          </p>

          <h2>Changes to this policy</h2>
          <p>
            We may update this Privacy Policy from time to time. We&apos;ll update the
            &quot;Last updated&quot; date above when we do.
          </p>

          <h2>Contact</h2>
          <p>
            Questions about this policy can be sent through the contact link in your
            billing portal or account confirmation email.
          </p>
        </div>
      </div>
    </section>
  );
}
