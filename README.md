# China Travel FAQ

A static FAQ site for foreign travelers visiting China, built with **Hugo**. Designed for SEO and GEO (generative engine optimization): clean structure, automatic JSON-LD structured data, and AI-crawler-friendly configuration.

- **Planned domain:** `https://chinatravelfaq.com/`
- **Deploy target:** Cloudflare Pages (Git auto-build)
- **Content:** 11 cornerstone English FAQ guides across 4 categories

## Project structure

```
chinatravelfaq/
├── hugo.toml                 # Site config: baseURL, menus, taxonomies, permalinks
├── archetypes/default.md     # Template for new articles (with faqs + CTA fields)
├── layouts/
│   ├── index.html            # Homepage: category cards + latest guides
│   ├── _default/
│   │   ├── baseof.html       # Site shell
│   │   ├── single.html       # Article page — auto-injects FAQPage / Article JSON-LD
│   │   ├── list.html         # /faq/ section listing
│   │   ├── taxonomy.html     # /categories/ index (all categories)
│   │   └── term.html         # /categories/xxx/ aggregate pages
│   └── partials/             # head, header, footer
├── content/
│   ├── _index.md
│   ├── faq/                  # The 11 cornerstone guides
│   └── about.md, privacy.md, terms.md
├── static/
│   ├── css/style.css
│   ├── robots.txt            # Allows GPTBot, ClaudeBot, PerplexityBot, etc.
│   └── llms.txt              # Site summary for LLMs
├── content-calendar.md       # Editorial plan (not published)
└── 00-START-HERE.md          # Quick start
```

## Local preview

```bash
# Include drafts, bind to all interfaces
hugo server -D --bind 0.0.0.0 --port 1313
```

Open `http://localhost:1313`.

## Build

```bash
hugo --gc --minify
```

Output goes to `public/` (git-ignored).

## Adding a new guide

```bash
hugo new faq/your-slug.md
```

Then edit the file:
1. Set `draft: false`.
2. Fill `description`, `lede`, `categories` (one of the four exact names below) and 3 `faqs` Q&A pairs.
3. (Optional) `cta_url` / `cta_text` add a CTA box at the end of the article. Leave them empty — the box is hidden by default.
4. `single.html` generates the JSON-LD automatically — do **not** hand-write schema.

**The four exact category names** (must match the menu in `hugo.toml`):
`Before You Go`, `Money and Payment`, `Getting Around`, `Safety and Practical`

## Before you publish — checklist

- [ ] Change `baseURL` in `hugo.toml` to your real domain (keep trailing slash).
- [ ] Replace the placeholder `google-site-verification` code in `layouts/_partials/head.html`, or remove that block.
- [ ] The articles ship with **no affiliate or booking links**. If you later join an affiliate programme, set `cta_url`, `cta_text` and `cta_note` (the disclosure line), and update `content/about.md` + `content/terms.md` to match.
- [ ] Verify visa and tax-refund facts against official sources — these change often.
- [ ] Publish gradually: 2–3 guides per week (see `content-calendar.md`). Do not dump all 11 at once.

## Deploy to Cloudflare Pages

**Option A — Git auto-build (recommended)**
1. Push this repo to GitHub.
2. Cloudflare Pages → **Create a project** → connect the GitHub repo.
3. Build command: `hugo --gc --minify`
4. Build output directory: `public`
5. Environment variable: `HUGO_VERSION` = `0.145.0` (or your installed version).
6. Add your custom domain `chinatravelfaq.com` in Pages → Custom domains.

**Option B — Direct upload**
1. Run `hugo --gc --minify` locally.
2. In Cloudflare Pages choose **Direct Upload** and upload the `public/` folder.

## After going live

1. Submit `https://chinatravelfaq.com/sitemap.xml` to Google Search Console and Bing Webmaster Tools.
2. Verify site ownership for the `google-site-verification` meta tag.
3. Confirm `robots.txt` and `llms.txt` are reachable at the root.
4. Check that article pages render valid JSON-LD (Google Rich Results Test).

## License

Content is original to this project. See `terms.md` for usage.
