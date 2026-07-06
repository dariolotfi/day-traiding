import type { Metadata } from "next";
import { site } from "@/lib/site-config";

export const metadata: Metadata = {
  title: "Terms of Service",
  description: "Terms of Service for AlphaForge.",
};

export default function TermsPage() {
  return (
    <section className="py-20">
      <div className="container-page max-w-3xl">
        <div className="prose-invert-custom">
          <h1>Terms of Service</h1>
          <p className="text-sm text-slate-500">Last updated: {new Date().getFullYear()}</p>

          <p>
            These Terms of Service (&quot;Terms&quot;) govern your access to and use of{" "}
            {site.name} (&quot;we&quot;, &quot;us&quot;), including our website, documentation, and the Pine
            Script strategy files we license (collectively, the &quot;Service&quot;). By
            subscribing to or otherwise using the Service, you agree to these Terms.
          </p>

          <h2>1. The Service</h2>
          <p>
            The Service provides a license to use rule-based trading strategy source
            code within TradingView, along with related documentation and support. The
            Service does not manage funds, execute trades on your behalf, or provide
            personalized investment advice. See our{" "}
            <a href="/legal/risk-disclosure">Risk Disclosure</a> for details.
          </p>

          <h2>2. Subscriptions &amp; billing</h2>
          <p>
            Paid plans are billed in advance on a recurring basis (monthly, unless stated
            otherwise) through our payment processor. Subscriptions renew automatically
            until cancelled. You can cancel at any time through your billing portal;
            cancellation stops future renewals but does not refund the current billing
            period, since access to the strategy file is delivered instantly upon
            payment. We may change pricing for future billing periods with reasonable
            notice.
          </p>

          <h2>3. License grant</h2>
          <p>
            Subject to your compliance with these Terms and payment of applicable fees,
            we grant you a limited, non-exclusive, non-transferable license to use the
            strategy files for your own trading and analysis. You may not resell,
            sublicense, redistribute, or publicly republish the strategy source code, in
            whole or in part.
          </p>

          <h2>4. Acceptable use</h2>
          <p>
            You agree not to: (a) reverse engineer the Service beyond what is permitted
            by the license granted here; (b) use the Service in a way that violates
            applicable law or the terms of your broker or exchange; or (c) misrepresent
            your affiliation with {site.name}.
          </p>

          <h2>5. No investment advice; assumption of risk</h2>
          <p>
            You acknowledge that all trading decisions are your own, that trading
            involves substantial risk of loss, and that we make no guarantee of profit.
            See our <a href="/legal/risk-disclosure">Risk Disclosure</a>, which is
            incorporated into these Terms by reference.
          </p>

          <h2>6. Disclaimer of warranties</h2>
          <p>
            The Service is provided &quot;as is&quot; and &quot;as available&quot; without warranties of any
            kind, whether express or implied, including implied warranties of
            merchantability, fitness for a particular purpose, and non-infringement. We
            do not warrant that the Service will be uninterrupted, error-free, or
            profitable to use.
          </p>

          <h2>7. Limitation of liability</h2>
          <p>
            To the maximum extent permitted by law, {site.name} and its owners will not
            be liable for any indirect, incidental, special, consequential, or punitive
            damages, or any loss of profits, trading losses, or data, arising out of or
            related to your use of the Service, even if advised of the possibility of
            such damages. Our total liability for any claim will not exceed the amount
            you paid us in the twelve months preceding the claim.
          </p>

          <h2>8. Termination</h2>
          <p>
            We may suspend or terminate your access to the Service if you violate these
            Terms. You may stop using the Service and cancel your subscription at any
            time.
          </p>

          <h2>9. Changes to these Terms</h2>
          <p>
            We may update these Terms from time to time. Continued use of the Service
            after changes take effect constitutes acceptance of the revised Terms.
          </p>

          <h2>10. Contact</h2>
          <p>
            Questions about these Terms can be sent through the contact link in your
            billing portal or account confirmation email.
          </p>
        </div>
      </div>
    </section>
  );
}
