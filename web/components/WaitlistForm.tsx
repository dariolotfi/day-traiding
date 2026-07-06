"use client";

import { useEffect, useState } from "react";

export default function WaitlistForm() {
  const [status, setStatus] = useState<"idle" | "joined" | "invalid">("idle");

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const value = params.get("waitlist");
    if (value === "joined" || value === "invalid") {
      // One-time sync from the URL on mount, not a render-cascade concern.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setStatus(value);
    }
  }, []);

  return (
    <div className="mt-3">
      <form action="/api/waitlist" method="POST" className="flex gap-2">
        <input
          type="email"
          name="email"
          required
          placeholder="you@email.com"
          className="w-full min-w-0 rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white placeholder:text-slate-500 focus:border-edge-emerald focus:outline-none"
        />
        <button type="submit" className="btn-secondary shrink-0 px-4 py-2">
          Join
        </button>
      </form>
      {status === "joined" && (
        <p className="mt-2 text-xs text-edge-emerald">You&apos;re on the list — thanks!</p>
      )}
      {status === "invalid" && (
        <p className="mt-2 text-xs text-edge-rose">That didn&apos;t look like a valid email — try again.</p>
      )}
    </div>
  );
}
