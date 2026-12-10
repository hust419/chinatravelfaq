# Deploy to Cloudflare (Workers Builds)

This is the **verified, working** deployment path for this Hugo site — from an empty GoDaddy domain to a live site at `https://chinatravelfaq.com`.

Repository: <https://github.com/hust419/chinatravelfaq>

---

## Architecture

```
GitHub push → Workers Builds (CI) → hugo build → wrangler deploy
            → Cloudflare Workers Static Assets → chinatravelfaq.com
```

- **Build**: Hugo 0.145.0 (pinned via `HUGO_VERSION`), outputs to `public/`
- **Hosting**: Cloudflare Workers Static Assets (no Worker script needed)
- **DNS**: Cloudflare is authoritative nameserver; domain registered at GoDaddy
- **SSL**: Cloudflare-issued (Let's Encrypt), auto-renewed

---

## 1. Create the Worker project

As of late 2026 the Cloudflare dashboard uses a unified creation flow:

1. <https://dash.cloudflare.com/> → **Workers & Pages** → **Create application**
2. **From Git repository** → **Continue with GitHub** → authorize → pick `hust419/chinatravelfaq`
3. Project name: `chinatravelfaq` — **must match** `name` in `wrangler.jsonc`
4. You land on the **Create and deploy** step with two command fields.

> This flow is **Workers Builds**, not the older Pages form. Both work for static Hugo, but the build settings live in different places. This guide follows Workers Builds because that is the current default UI.

---

## 2. Build configuration (verified values)

In **Settings → Build**, set:

| Field | Value |
|---|---|
| **Build command** | `hugo --gc --minify --baseURL https://chinatravelfaq.com` |
| **Deploy command** | `npx wrangler deploy` (default — leave as is) |
| **Root directory** | `/` |
| **Include paths** | `*` (default) |
| **Exclude paths** | `node_modules/**, .git/` (default) |

In **Settings → Build → Build variables and secrets**, add:

| Name | Value |
|---|---|
| `HUGO_VERSION` | `0.145.0` |

### Why these exact values

- **Build command is mandatory.** If left empty, `wrangler deploy` triggers auto-configuration, which guesses `npx hugo` — **Hugo is not an npm package**, so the build fails with `npm error could not determine executable to run`.
- **`hugo` is preinstalled** in the Workers Builds image (default `extended_0.147.7`), so call `hugo` directly, never `npx hugo`.
- **`HUGO_VERSION=0.145.0`** pins the locally verified version and avoids surprises from newer Hugo template rules.
- **`--baseURL https://chinatravelfaq.com`** is hardcoded because Workers Builds has no `CF_PAGES_URL` variable (that is Pages-only). This makes canonical URLs and `sitemap.xml` point to the real domain on **every** deploy, including previews.

### Repository config (`wrangler.jsonc`)

```jsonc
{
  "$schema": "node_modules/wrangler/config-schema.json",
  "name": "chinatravelfaq",
  "compatibility_date": "2026-12-10",
  "observability": { "enabled": true },
  "assets": {
    "directory": "public",
    "not_found_handling": "404-page"
  }
}
```

- `name` **must** equal the dashboard project name.
- `assets.directory` points Workers at Hugo's output — this replaces the "Build output directory" field found in Pages.
- No `main` entry: this is a pure static site, Cloudflare serves files directly.

---

## 3. Deploy

Save settings, then **Deployments → Retry** (or push any commit). Expected log tail:

```
[build] Running: hugo --gc --minify --baseURL https://chinatravelfaq.com
Total in 1234 ms
Uploading assets ... Done
Deployed! https://chinatravelfaq.<account>.workers.dev
```

Every push to `main` triggers a production build automatically.

---

## 4. Bind the custom domain

### 4.1 Move DNS from GoDaddy to Cloudflare (free plan)

Workers Custom Domains require the hostname to live in an **active Cloudflare zone**. Apex domains cannot use a plain CNAME, so authoritative DNS must move to Cloudflare.

1. Cloudflare dashboard → **Domains** → **Onboard a domain**
2. Enter `chinatravelfaq.com`, choose **Free** plan
3. Choose **Quick scan** for existing records, then **Continue**
4. **Review scanned records carefully:**
   - Keep **MX records** and `mail` / `autodiscover` CNAMEs if you use GoDaddy email — losing MX breaks incoming mail.
   - Keep TXT records for SPF / DKIM / DMARC (e.g. `_dmarc.chinatravelfaq.com`).
   - GoDaddy's `_dominconnect` CNAME is harmless, keep it.
5. Copy the **two nameservers** Cloudflare assigns
6. **GoDaddy** → **My Products** → domain → **DNS / Nameservers** → **Change nameservers → Custom**:
   - Delete all existing authoritative nameservers
   - Paste the two Cloudflare nameservers exactly
7. **If DNSSEC is enabled at GoDaddy, turn it off first** (remove the DS record), or the domain will not resolve.
8. Wait for Cloudflare to show **Active** (minutes to hours).

> Do **not** transfer the registration to Cloudflare — just change nameservers. Keep renewing at GoDaddy.

### 4.2 Remove conflicting DNS records (the gotcha)

When the domain was onboarded, quick scan imported GoDaddy's old **A records** for the apex. Workers refuses to add a Custom Domain while any manually managed A/AAAA/CNAME exists for that hostname:

```
Hostname 'chinatravelfaq.com' already has externally managed DNS
records (A, CNAME, etc). Delete them first or try a different hostname.
```

Go to **Domains → chinatravelfaq.com → DNS → Records** and delete **only**:

| Name | Type | Content (example) |
|---|---|---|
| `@` / `chinatravelfaq.com` | A | `15.197.148.33` |
| `@` / `chinatravelfaq.com` | A | `3.33.130.190` |

Keep everything else: MX, TXT/DMARC, `_dominconnect`, `www`, `mail`.

### 4.3 Add the Custom Domain

1. Worker → **Settings → Domains & Routes → Add → Custom Domain**
2. **Subdomain: leave empty** (the UI may pre-fill `www` — delete it; "Leave empty for root domain")
3. Enable for: **Production**
4. **Add domain**

Cloudflare creates the DNS record and issues an SSL certificate automatically (usually < 1 minute).

### 4.4 Optional: `www` support

Workers Custom Domains match hostnames exactly — `www` and apex are separate. To support both:

1. Add a second Custom Domain with Subdomain `www`
2. Add a **Redirect Rule**: `www.chinatravelfaq.com` → `chinatravelfaq.com` (301)
3. Add a proxied A record for `www` → `192.0.2.0` (reserved placeholder; Cloudflare intercepts it for the redirect)

---

## 5. Verify

```bash
curl -sI https://chinatravelfaq.com/ | head -10        # 200 + TLS
curl -s  https://chinatravelfaq.com/robots.txt | head
curl -s  https://chinatravelfaq.com/llms.txt | head
curl -s  https://chinatravelfaq.com/sitemap.xml | head -c 200
curl -s  https://chinatravelfaq.com/how-to-pay-in-china/ \
  | grep -oE 'rel=canonical href=[^ >]+'              # must be chinatravelfaq.com
```

Verified result (2026-12-10):

- Homepage: **HTTP 200**
- TLS: Let's Encrypt, valid to 2027-03-10
- `/robots.txt`, `/llms.txt`, `/sitemap.xml`, article pages: all **HTTP 200**
- Canonical: `https://chinatravelfaq.com/how-to-pay-in-china/`

---

## 6. After launch

- [ ] Submit the domain and `sitemap.xml` in [Google Search Console](https://search.google.com/search-console)
- [ ] Articles contain no affiliate links by default. Only add `cta_url` if you actually join an affiliate programme, and disclose it in `about.md` + `terms.md`
- [ ] Re-check visa, tax-refund and payment facts against official sources
- [ ] Add AdSense code to `layouts/partials/head.html` once approved
- [ ] Revoke any temporary GitHub PAT that was used for setup

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `npm error could not determine executable to run` | Build command empty → auto-config guessed `npx hugo` | Set Build command to `hugo --gc --minify --baseURL https://chinatravelfaq.com` |
| `Worker name ... doesn't match` | Dashboard project name ≠ `wrangler.jsonc` `name` | Make them identical |
| `Hostname ... already has externally managed DNS records` | Old apex A records from GoDaddy | Delete apex A/AAAA/CNAME records (keep MX/TXT) |
| Site loads but links go to `pages.dev` / wrong domain | Wrong `baseURL` at build time | Use the hardcoded `--baseURL https://chinatravelfaq.com` build command |
| Domain won't resolve after nameserver change | DNSSEC DS record still at GoDaddy | Remove DNSSEC at registrar |
| CSS missing | Wrong assets directory | `wrangler.jsonc` → `assets.directory = "public"` |

---

## Alternative: Cloudflare Pages (classic flow)

If you prefer Pages instead of Workers Builds, in **Create application** scroll to the bottom and choose **Continue to Pages** → **Import an existing Git repository**. There the fields are:

| Field | Value |
|---|---|
| Build command | `hugo --gc --minify --baseURL "$CF_PAGES_URL"` |
| Build output directory | `public` |
| `HUGO_VERSION` | `0.145.0` |

Custom domain binding on Pages also requires moving DNS to Cloudflare, but Pages auto-redirects `www` → apex once both are added.
