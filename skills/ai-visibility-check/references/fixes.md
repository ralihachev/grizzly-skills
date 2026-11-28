# How to fix each finding

Per finding, then per platform. Menus in hosted builders and dashboards change often: describe
where to look, and tell the user to search the platform's help for the setting name if the menu
moved.

## robots.txt examples

**Open to everything** (good default for most sites):

```
User-agent: *
Allow: /

Sitemap: https://www.example.com/sitemap.xml
```

**Found in AI search, not used for training:**

```
User-agent: *
Allow: /

# Training crawlers and training-control tokens: opt out
User-agent: GPTBot
User-agent: ClaudeBot
User-agent: CCBot
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: Meta-ExternalAgent
User-agent: Bytespider
Disallow: /

Sitemap: https://www.example.com/sitemap.xml
```

Search and user-fetch bots (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User,
PerplexityBot, Perplexity-User, DuckAssistBot, Googlebot, Bingbot) fall under `User-agent: *` and
stay allowed. Several `User-agent` lines in a row share the rules below them.

**Keep private areas out, everything else open:**

```
User-agent: *
Disallow: /admin/
Disallow: /cart
Disallow: /checkout
Allow: /

Sitemap: https://www.example.com/sitemap.xml
```

Rules: the longest matching path wins; if an Allow and a Disallow are equally long, Allow wins. A
bot that has its own `User-agent` group ignores the `*` group completely, so repeat any rules it
should also follow. `*` matches anything, `$` anchors the end (`Disallow: /*.pdf$`).

Optional Content-Signal (inside the `*` group, e.g. right after `User-agent: *`):
`Content-Signal: search=yes, ai-input=yes, ai-train=no`

## By finding

| Finding | Fix |
|---|---|
| robots.txt blocks AI search / user bots | Remove the matching Disallow or give those bots their own `Allow: /` group. Check for a CMS/SEO plugin or CDN toggle that writes robots.txt for you (below). |
| Firewall blocks or challenges search bots | Cloudflare: see below. Other WAFs (Sucuri, Wordfence, AWS WAF, Vercel Firewall): allow verified bots, remove user-agent rules that match "bot". Confirm in the log. |
| Pages empty without JavaScript | Render HTML on the server or at build time (see SPAs below). A quick check: `curl -s URL | grep -c "some sentence from the page"` should be 1 or more. |
| noindex on pages you want found | Remove `<meta name="robots" content="noindex">` or the `X-Robots-Tag: noindex` header. WordPress: Settings > Reading > uncheck "Discourage search engines". Yoast/Rank Math: per-page advanced settings. Webflow: page settings, and check the site isn't still on a staging domain. |
| No sitemap / not in robots.txt | Most platforms generate one (below). Add `Sitemap: https://full-url/sitemap.xml` to robots.txt. |
| Soft 404 (unknown URLs return 200) | Return status 404 for unknown paths. SPA hosts: configure a real 404 page instead of rewriting every path to index.html. |
| /llms.txt returns HTML | Put a real `llms.txt` file in the folder served as the site root (`public/`, `static/`), or let it 404. |
| No llms.txt (optional) | A Markdown file at `/llms.txt`: `# Site name`, `> one-line summary`, then `## Sections` with `- [Page title](https://full-url): one-line description`. Only real pages. |
| Missing title / description | Unique `<title>` (50-60 characters) and `<meta name="description">` (120-160) per page. Builders have per-page SEO settings. |
| No JSON-LD | Homepage: Organization (or Person) + WebSite. Posts: Article/BlogPosting with author and dates. Products: Product with the real price. FAQPage only for a visible FAQ. BreadcrumbList where there are breadcrumbs. Validate at https://validator.schema.org. |
| FAQ schema doesn't match the page | Every question in FAQPage JSON-LD must appear on the page with the same answer. Remove extra ones or show them. |
| Invalid JSON-LD | Paste it into validator.schema.org; usual causes are trailing commas, unescaped quotes, template tags left unrendered. |
| http doesn't redirect to https | Cloudflare: SSL/TLS > Edge Certificates > Always Use HTTPS. nginx: `return 301 https://$host$request_uri;` in the port 80 server block. Most hosts have a "force HTTPS" toggle. |
| Canonical missing / pointing elsewhere | `<link rel="canonical" href="https://full-url-of-this-page">`. Pointing elsewhere is right only for real duplicates. |
| No lang | `<html lang="en">`. |
| No OG tags | `og:title`, `og:description`, `og:image` (absolute URL, 1200x630), `og:type`. |
| Images without alt | Describe meaningful images; `alt=""` for decoration. |
| Homepage doesn't link About/Contact | Add them to the header or footer. Assistants and people look for who's behind a site. |

## By platform

### Cloudflare (any site behind it)

- **AI Crawl Control** (dashboard > your domain > AI Crawl Control, older accounts: Security >
  Bots): lists AI crawlers with allowed/blocked counts. Set search and user-fetch crawlers to
  Allow; decide on training crawlers.
- **Block AI bots / "AI Scrapers and Crawlers"** toggle (Security > Bots or Security Settings):
  when on, it blocks a list of AI bots that can include search bots. Turn it off if you want AI
  citations, then block only training crawlers in robots.txt or per crawler in AI Crawl Control.
- **Bot Fight Mode / Super Bot Fight Mode**: can challenge automated traffic. Verified bots are
  normally let through; check Security > Events for the bot names.
- **Managed robots.txt**: Cloudflare can prepend its own rules and Content-Signal lines to your
  robots.txt. Check what's actually served at /robots.txt.
- **AI Labyrinth** (Bot settings): serves decoy pages to crawlers that ignore rules; leave it off
  if you're unsure, it shouldn't affect well-behaved bots.
- **Email Address Obfuscation** (Scrape Shield): rewrites emails into JavaScript; crawlers see
  `[email protected]`. Turn it off if you want your contact email readable.
- **Always Use HTTPS**: SSL/TLS > Edge Certificates.

Confirm with Security > Events filtered by user agent (e.g. contains "OAI-SearchBot").

### Static sites on nginx / Apache / any file host

- robots.txt, sitemap.xml and llms.txt are plain files in the web root.
- nginx extensionless URLs: `try_files $uri $uri.html $uri/ =404;` (the `=404` keeps soft 404s away).
- Redirect old URLs that bots still hit: `location = /old-page { return 301 /new-page; }`.
- Check access logs for bots: `grep -E "GPTBot|OAI-SearchBot|ClaudeBot|Claude-SearchBot|PerplexityBot" access.log | awk '{print $9}' | sort | uniq -c`.

### Vercel / Netlify

- Files in `public/` are served as-is: `public/robots.txt`, `public/llms.txt`.
- Vercel Firewall: check "Bot protection"/attack challenge settings and custom rules; verified
  bots can be allowed. Netlify: check any edge functions or firewall rules matching user agents.
- SPA rewrites: a catch-all rewrite to `/index.html` makes every URL return 200. Netlify: add a
  `404.html`, and use `/* /index.html 200` only when you've prerendered real pages. Vercel: avoid
  `"rewrites": [{"source": "/(.*)", "destination": "/"}]` for static sites; prefer prerendering.

### WordPress

- robots.txt: Yoast (SEO > Tools > File editor) or Rank Math (General Settings > Edit
  robots.txt), or a real `robots.txt` file in the site root (it overrides WordPress's virtual one).
- Sitemap: WordPress core serves `/wp-sitemap.xml`; Yoast/Rank Math serve `/sitemap_index.xml`.
- "Discourage search engines from indexing this site" (Settings > Reading) adds noindex
  everywhere. Uncheck it.
- Security plugins (Wordfence, Sucuri, "block AI bots" plugins) can block crawlers by user agent.
- JSON-LD: Yoast/Rank Math add Organization, WebSite, Article and BreadcrumbList automatically.

### Webflow / Framer / Squarespace / Wix

- Webflow: Site settings > SEO: robots.txt editor, auto-generated sitemap toggle, and "Disable
  Webflow subdomain indexing". Per-page SEO and Open Graph in page settings. JSON-LD goes in
  page settings > Custom code (before `</head>`), CMS fields can fill it in.
- Framer: Site settings > SEO for robots/sitemap/meta; custom code for JSON-LD.
- Squarespace and Wix generate robots.txt and sitemaps; check their SEO panel for "block AI
  crawlers" options and turn off any that include search bots.
- llms.txt: Webflow and some builders can't serve arbitrary root files; skip it (it's optional)
  or use a redirect to a hosted file only if the platform allows.

### React / Vite / Create React App single-page apps

The HTML is an empty `<div id="root">` until JavaScript runs. Most AI crawlers and live fetchers
don't run JavaScript. Options, easiest first:

1. **Prerender at build time** (pages are mostly static): `vite-plugin-prerender` style plugins,
   `react-snap`, or move marketing pages to a static site generator (Astro is the gentlest move).
2. **Use a framework with SSR/SSG**: Next.js (App Router renders on the server by default),
   Remix/React Router framework mode, TanStack Start; Vue: Nuxt; Svelte: SvelteKit (prerender).
3. **Prerender service** (Prerender.io and similar) that serves rendered HTML to bots. Works, but
   it's another moving part, and the served HTML must match what users see.

Also: keep the marketing site (home, pricing, about, docs, blog) server-rendered even if the app
itself stays a SPA behind login.

### Next.js / Nuxt / Astro / Hugo / Jekyll / Eleventy

- Usually render HTML already. Check that important pages aren't marked `"use client"` with data
  fetched only in the browser.
- Next.js: `app/robots.ts` and `app/sitemap.ts` generate both; metadata API for titles,
  descriptions, canonical (`alternates.canonical`) and OG.
- Astro: `@astrojs/sitemap`; `public/robots.txt`, `public/llms.txt`.
- Hugo/Jekyll/Eleventy: sitemap built in or via plugin; static files in `static/` or the root.
