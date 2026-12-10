# Deploy to Cloudflare Pages

Step-by-step guide to publish this Hugo site on Cloudflare Pages (free tier).

Repository: <https://github.com/hust419/chinatravelfaq>

---

## 0. Prerequisites

- The GitHub repo exists and `main` has content.
- A Cloudflare account (free plan is enough).

---

## 1. Create the Pages project

1. Open the Cloudflare dashboard: <https://dash.cloudflare.com/>
2. Left sidebar → **Workers & Pages**
3. Click **Create application** → **Pages** tab → **Connect to Git**
4. Authorize Cloudflare for GitHub if prompted, then pick the repo **`hust419/chinatravelfaq`**
5. Click **Begin setup**

> If Cloudflare lists no repos, click **Configure GitHub App** / **Add account** and grant access to the `chinatravelfaq` repo only.

---

## 2. Build settings (the important part)

| Field | Value |
|---|---|
| **Project name** | `chinatravelfaq` → site becomes `https://chinatravelfaq.pages.dev` |
| **Production branch** | `main` |
| **Framework preset** | `Hugo` (if the preset is missing, choose **None** and fill the fields below) |
| **Build command** | `hugo --gc --minify --baseURL "$CF_PAGES_URL"` |
| **Build output directory** | `public` |

### Environment variables (expand "Environment variables (advanced)")

| Variable | Value |
|---|---|
| `HUGO_VERSION` | `0.145.0` |
| `HUGO_ENV` | `production` |

Notes:

- `HUGO_VERSION` must be set, otherwise Cloudflare uses an old bundled Hugo and the build fails on `layouts/partials` (the `_partials` name changed in 0.146).
- If `0.145.0` is unavailable, try `0.140.0` or `0.145.0` variants; any **0.128 ≤ version < 0.146** works with this theme.
- `--baseURL "$CF_PAGES_URL"` rewrites all canonical URLs and sitemap entries to whatever domain the site is served from, so preview deploys and the `.pages.dev` domain both work without editing `hugo.toml`.

---

## 3. Deploy

Click **Save and Deploy**. The first build takes 1–3 minutes.

Expected log tail:

```
Total in 1234 ms
✔ Finished in 345 ms
```

Then open `https://chinatravelfaq.pages.dev`.

### Post-deploy checks

```bash
curl -sI https://chinatravelfaq.pages.dev/ | head -20          # 200 + security headers
curl -s  https://chinatravelfaq.pages.dev/robots.txt | head    # AI crawlers allowed
curl -s  https://chinatravelfaq.pages.dev/sitemap.xml | head -c 300
curl -s  https://chinatravelfaq.pages.dev/llms.txt | head
```

Verify one article returns valid JSON-LD:

```bash
curl -s https://chinatravelfaq.pages.dev/how-to-pay-in-china/ \
  | grep -o 'application/ld+json.*</script>' | head -c 400
```

---

## 4. Bind the custom domain (`chinatravelfaq.com`)

Only do this **after** the `.pages.dev` site works.

> **Apex domains (`chinatravelfaq.com`) require the domain to be a Cloudflare zone.** Adding only a CNAME record at GoDaddy works for subdomains (e.g. `www.chinatravelfaq.com`) but **not** for the bare domain. On the free plan you must move authoritative DNS to Cloudflare.

### 4.1 Move DNS from GoDaddy to Cloudflare (free plan)

1. Cloudflare dashboard → **Domains** → **Onboard a domain**
2. Enter the apex domain `chinatravelfaq.com` and select the **Free** plan
3. Choose **Quick scan** for existing DNS records, then **Continue**
4. **Review the scanned records carefully — this is the #1 gotcha:**
   - If you use **GoDaddy email**, make sure the **MX records** and any `email`, `mail`, `autodiscover` CNAMEs were carried over. Losing MX = your inbox stops receiving mail.
   - Keep any TXT records used for SPF/DKIM/DMARC and domain verification.
5. Cloudflare assigns **two nameservers** (e.g. `ada.ns.cloudflare.com`, `bob.ns.cloudflare.com`). Copy them exactly — save them somewhere, you need them in a minute.
6. **GoDaddy** → **My Products** → the domain → **DNS** / **Nameservers** → **Change nameservers** → select **Custom**:
   - **Delete** all existing authoritative nameservers
   - Paste the two Cloudflare nameservers, one per line
   - Save
7. **If DNSSEC is enabled at GoDaddy, turn it off first** (remove the DS record), otherwise the domain will not resolve after the change.
8. Wait for Cloudflare to show **Active** in the dashboard (a few minutes; can take up to 24 h). During this window the site may briefly be unreachable.

> You do **not** need to transfer the domain registration to Cloudflare — just change the nameservers. Keep paying renewal at GoDaddy.

### 4.2 Attach the domain to the Pages project

1. Project → **Custom domains** → **Set up a custom domain**
2. Enter `chinatravelfaq.com` → **Continue**
3. Since the domain is now a Cloudflare zone, Cloudflare creates the proxied CNAME automatically → **Activate domain**
4. Repeat for `www.chinatravelfaq.com` — once both exist, Cloudflare redirects `www` → apex automatically

TLS certificates are issued automatically (usually under a minute).

> **Important:** do not manually add the CNAME at GoDaddy before associating the domain in the Pages dashboard — that produces a `522` error. Always use the **Set up a custom domain** flow first.

TLS is issued automatically (usually < 1 minute).

### After the custom domain is live

Switch canonical URLs from `.pages.dev` to the real domain:

1. Project → **Settings** → **Environment variables** → add
   `CUSTOM_BASEURL` = `https://chinatravelfaq.com`
2. Project → **Settings** → **Build & deployments** → change the build command to:

   ```
   hugo --gc --minify --baseURL "${CUSTOM_BASEURL:-$CF_PAGES_URL}"
   ```

3. **Deployments** → **Retry deployment** (or push any commit)

Now production builds canonicalise to `chinatravelfaq.com` while preview deployments still use their own URL.

---

## 5. Automatic deploys

Already on by default: every push to `main` triggers a production build. Every other branch / PR gets its own preview URL (`<branch>.chinatravelfaq.pages.dev`).

To disable previews: **Settings → Build & deployments → Preview deployments → None**.

---

## 6. Before you go live (content checklist)

- [ ] Replace every `cta_url` in `content/faq/*.md` with your real affiliate / booking link
- [ ] Re-verify visa, tax-refund and payment facts against official sources (policies change often)
- [ ] Add the AdSense script to `layouts/partials/head.html` once approved, then re-check page speed
- [ ] Submit `sitemap.xml` in [Google Search Console](https://search.google.com/search-console)
- [ ] Fill in a real contact address in `content/about.md` and `content/privacy.md`

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Error: module "..." not found` | No Hugo modules used here — usually a wrong Hugo version | Set `HUGO_VERSION=0.145.0` |
| `failed to render pages: partial "head.html" not found` | Hugo < 0.146 expects `layouts/_partials` | Use Hugo ≥ 0.146 or keep the current `layouts/partials` layout with `HUGO_VERSION=0.145.0` |
| Site loads but CSS is missing | `baseURL` mismatch | Make sure the build command passes `--baseURL "$CF_PAGES_URL"` |
| Pages links point to `chinatravelfaq.com` but domain is not live | `hugo.toml` `baseURL` used as-is | Add `--baseURL` to the build command (step 2) |
| Build succeeds, page is blank | Wrong output directory | Must be `public` |

---

## Alternative: direct upload (no Git integration)

```bash
# local machine
hugo --gc --minify --baseURL "https://chinatravelfaq.pages.dev/"
npx wrangler pages deploy public --project-name chinatravelfaq
```

Requires `wrangler login`. Git integration is preferred because it rebuilds on every push.
