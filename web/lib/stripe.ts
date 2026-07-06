import Stripe from "stripe";

let stripeClient: Stripe | null = null;

/** Returns a lazily-initialized Stripe client, or null if STRIPE_SECRET_KEY isn't set. */
export function getStripe(): Stripe | null {
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return null;
  if (!stripeClient) {
    stripeClient = new Stripe(key);
  }
  return stripeClient;
}
