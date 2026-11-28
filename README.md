# TechTonicFlow website (Cloudflare Worker)

A one-page site served from Cloudflare's edge, plus a small Worker that handles the contact form.
Everything here fits in Cloudflare's free Workers plan (100,000 requests a day).

## What's in the project

| Path | What it is |
|---|---|
| `public/index.html` | The page |
| `public/assets/site.css`, `site.js` | Styles and form behaviour |
| `public/404.html` | Page shown for broken links |
| `public/_headers` | Security headers (CSP, no framing, etc.) |
| `src/index.js` | The Worker: `POST /api/contact` validates the form, drops spam, forwards to Formspree |
| `wrangler.jsonc` | Cloudflare config, including your Formspree endpoint |

Form requests go: browser -> your Worker (`/api/contact`) -> Formspree -> your inbox.
Your Formspree ID never appears in the page, and bots that fill the hidden field or submit
within 3 seconds are quietly dropped.

## Deploy option A: from your computer (about 5 minutes)

1. Install Node.js 20 or later from https://nodejs.org
2. Open a terminal in this folder and run:
   ```
   npm install
   npx wrangler login      # opens a browser to sign in to (or create) your free Cloudflare account
   npx wrangler deploy
   ```
3. Wrangler prints your live address, e.g. `https://techtonicflow.<your-subdomain>.workers.dev`.

To preview locally first: `npx wrangler dev`, then open http://localhost:8787

## Deploy option B: from GitHub (updates go live on every push)

1. Put this folder in a new GitHub repository.
2. In the Cloudflare dashboard: Workers & Pages -> Create -> Import a repository -> pick the repo.
3. Leave the build command empty and the deploy command as `npx wrangler deploy`. Save and deploy.

## Use your own domain (optional)

If you buy a domain (e.g. techtonicflow.co.uk) and add it to Cloudflare, go to your Worker ->
Settings -> Domains & Routes -> Add -> Custom domain. HTTPS is set up automatically.

## Booking calls from your Outlook calendar

The "Book a call" buttons go to `/book`, which the Worker redirects to your Microsoft Bookings page.
Bookings reads your Outlook calendar, so people can only pick times you're free, and the meeting
lands in your calendar with a Teams link.

1. Go to https://outlook.office.com/bookwithme (or open Bookings from the Microsoft 365 app launcher).
2. Create a meeting type, e.g. "30-minute intro call", set your available hours, make it public.
3. Copy its link and paste it into `BOOKING_URL` in `wrangler.jsonc`, then commit and push.

Until `BOOKING_URL` is set, `/book` takes people to the contact form instead.

## Common edits

- Change text: edit `public/index.html`, then deploy again.
- Change the form destination: edit `FORMSPREE_ENDPOINT` in `wrangler.jsonc`.
- Check the form is working after deploy: send yourself a test request; it lands in the inbox
  you used for Formspree. Logs are under your Worker -> Observability in the Cloudflare dashboard.
