// TechTonicFlow Worker
// Static pages in /public are served directly by Cloudflare.
// This script only handles /api/* — the contact form.

const MAX = { name: 100, email: 200, company: 150, area: 300, timeline: 60, estimate: 300, message: 5000 };

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

function originAllowed(request, env) {
  const origin = request.headers.get("origin");
  if (!origin) return true; // non-browser clients; Formspree still filters spam
  const self = new URL(request.url);
  if (origin === self.origin) return true;
  // Local testing through a Cloudflare quick tunnel (webrun): the Worker sees localhost, the browser sees trycloudflare.com.
  if (self.hostname === "localhost" && /^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/.test(origin)) return true;
  const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
  return allowed.includes(origin);
}

async function readBody(request) {
  const type = request.headers.get("content-type") || "";
  if (type.includes("application/json")) return await request.json();
  const form = await request.formData();
  return Object.fromEntries(form.entries());
}

function clean(value, limit) {
  return String(value ?? "").replace(/\u0000/g, "").trim().slice(0, limit);
}

async function handleContact(request, env) {
  if (request.method !== "POST") return json({ ok: false, error: "Use POST to send a request." }, 405);
  if (!originAllowed(request, env)) return json({ ok: false, error: "Requests from this site aren't accepted." }, 403);

  let raw;
  try {
    raw = await readBody(request);
  } catch {
    return json({ ok: false, error: "The form data couldn't be read. Refresh the page and try again." }, 400);
  }

  // Spam traps: a hidden field humans never fill, and a minimum time on the page.
  if (raw.website) return json({ ok: true });
  const started = Number(raw.started || 0);
  if (started && Date.now() - started < 3000) return json({ ok: true });

  const data = {
    name: clean(raw.name, MAX.name),
    email: clean(raw.email, MAX.email),
    company: clean(raw.company, MAX.company),
    area: clean([].concat(raw.area ?? []).join(", "), MAX.area),
    timeline: clean(raw.timeline, MAX.timeline),
    estimate: clean(raw.estimate, MAX.estimate),
    message: clean(raw.message, MAX.message),
  };

  const errors = {};
  if (!data.name) errors.name = "Enter your name.";
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(data.email)) errors.email = "Enter an email address like name@company.com.";
  if (data.message.length < 10) errors.message = "Tell me a little about what you want to automate (at least 10 characters).";
  if (Object.keys(errors).length) return json({ ok: false, error: "Check the highlighted fields.", fields: errors }, 422);

  // One flat record, ready to map to SharePoint list columns in Power Automate.
  const record = {
    id: crypto.randomUUID(),
    submittedAt: new Date().toISOString(),
    name: data.name,
    email: data.email,
    company: data.company,
    areas: data.area,
    timeline: data.timeline,
    estimate: data.estimate,
    message: data.message,
    source: new URL(request.url).host,
    country: request.cf?.country || "",
  };

  // 1. Power Automate flow (FLOW_URL is an encrypted Worker secret, never stored in the repo).
  if (env.FLOW_URL) {
    const flow = await fetch(env.FLOW_URL, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(record),
    }).catch((e) => ({ ok: false, status: String(e) }));
    if (flow.ok) return json({ ok: true, id: record.id });
    console.error("Power Automate flow failed", flow.status);
  }

  // 2. Backup: Formspree email, used only if the flow isn't set up or fails.
  if (env.FORMSPREE_ENDPOINT) {
    const fs = await fetch(env.FORMSPREE_ENDPOINT, {
      method: "POST",
      headers: { "content-type": "application/json", accept: "application/json" },
      body: JSON.stringify({
        ...record,
        _replyto: record.email,
        _subject: `New project request from ${record.name}${record.company ? ` (${record.company})` : ""}`,
      }),
    }).catch(() => null);
    if (fs && fs.ok) return json({ ok: true, id: record.id });
    console.error("Formspree forward failed", fs?.status);
  }

  return json({ ok: false, error: "Your request didn't go through. Email stephen@techtonicflow.onmicrosoft.com instead." }, 502);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/book") {
      // Sends visitors to your Microsoft Bookings page (set BOOKING_URL in wrangler.jsonc).
      const target = (env.BOOKING_URL || "").trim();
      return Response.redirect(target.startsWith("https://") ? target : `${url.origin}/#contact`, 302);
    }
    if (url.pathname === "/api/contact") return handleContact(request, env);
    if (url.pathname === "/api/health") return json({ ok: true });
    if (url.pathname.startsWith("/api/")) return json({ ok: false, error: "Not found." }, 404);
    return env.ASSETS.fetch(request);
  },
};
