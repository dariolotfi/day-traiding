import { NextRequest, NextResponse } from "next/server";
import { promises as fs } from "fs";
import path from "path";

function isValidEmail(email: string) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

export async function POST(req: NextRequest) {
  const form = await req.formData();
  const email = String(form.get("email") ?? "").trim();

  const referer = req.headers.get("referer");
  const redirectUrl = referer ? new URL(referer) : new URL("/", req.url);
  redirectUrl.hash = "";

  if (!isValidEmail(email)) {
    redirectUrl.searchParams.set("waitlist", "invalid");
    return NextResponse.redirect(redirectUrl, { status: 303 });
  }

  const webhookUrl = process.env.WAITLIST_WEBHOOK_URL;

  try {
    if (webhookUrl) {
      // Forward to an external automation (Zapier/Make/n8n/etc.) — configure this
      // for production, since the local-file fallback below doesn't persist on
      // most serverless hosts.
      await fetch(webhookUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, source: "alphaforge-website", ts: new Date().toISOString() }),
      });
    } else {
      const dataDir = path.join(process.cwd(), "data");
      await fs.mkdir(dataDir, { recursive: true });
      await fs.appendFile(
        path.join(dataDir, "waitlist.jsonl"),
        JSON.stringify({ email, ts: new Date().toISOString() }) + "\n"
      );
    }
  } catch {
    // Best-effort capture — don't block the user on a downstream failure.
  }

  redirectUrl.searchParams.set("waitlist", "joined");
  return NextResponse.redirect(redirectUrl, { status: 303 });
}
