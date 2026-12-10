# 🚀 Start Here — China Travel FAQ

You just cloned/generated the project. Follow these steps in order.

## Step 1 — Set your domain

Open `hugo.toml` and confirm `baseURL`:

```toml
baseURL = "https://chinatravelfaq.com/"
```

Keep the trailing `/`. If you are only previewing locally, leave it as is — Hugo handles local preview fine.

## Step 2 — Preview locally

```bash
hugo server -D --bind 0.0.0.0 --port 1313
```

Visit `http://localhost:1313`. You should see:
- A hero with "China Travel, Answered."
- Four category cards.
- A grid of latest guides.

Click a category and an article to confirm navigation works.

## Step 3 — Build

```bash
hugo --gc --minify
```

Static files appear in `public/`.

## Step 4 — Publish to GitHub + Cloudflare Pages

```bash
git init
git add .
git commit -m "Initial China Travel FAQ site"
git remote add origin https://github.com/<YOUR_USERNAME>/chinatravelfaq.git
git push -u origin main
```

Then in Cloudflare Pages: connect the repo, build command `hugo --gc --minify`, output `public`, set `HUGO_VERSION=0.145.0`.

## Step 5 — Before going live

- [ ] Replace `google-site-verification` placeholder in `layouts/_partials/head.html` (or delete that block).
- [ ] Nothing to fill for links — the articles carry no affiliate links. The `cta_url` field is optional and hidden when empty.
- [ ] Double-check visa / tax-refund facts against official sources.
- [ ] Publish 2–3 guides per week — see `content-calendar.md`. Do not publish all 11 on day one.

## What's included

- 11 cornerstone FAQ guides (English, JSON-LD auto-injected).
- 4-category navigation and taxonomy pages.
- SEO meta, canonical, Open Graph, sitemap.
- `robots.txt` + `llms.txt` for AI/GEO.
- Responsive CSS, no external dependencies.

Questions? See `README.md`.
