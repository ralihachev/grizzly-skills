#!/usr/bin/env python3
"""ai-visibility-check: can AI assistants and search engines read this site?

Checks robots.txt rules for AI and search crawlers, a sample of pages from the
sitemap, site files (llms.txt, sitemap.xml), basic trust signals, and whether
the homepage answers differently to bot user agents (firewall / challenge).

Standard library only. Python 3.8+.

    python3 check_site.py https://example.com
    python3 check_site.py https://example.com --max-pages 10 --json
    python3 check_site.py --self-test

By Roman Likhachev, Grizzly Templates. https://www.grizzlytemplates.com/claude-skills
"""

import argparse
import gzip
import http.client
import json
import random
import re
import socket
import ssl
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from datetime import datetime, timezone
from html.parser import HTMLParser

VERSION = "1.0"
TOOL_UA = "ai-visibility-check/1.0 (+https://www.grizzlytemplates.com/claude-skills)"
BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36")
MAX_BODY = 3 * 1024 * 1024

# Crawler tokens checked in robots.txt.
# kind: "search"  = builds a search index that AI answers cite (blocking it hides you)
#       "user"    = fetches a page live because a person asked the assistant about it
#       "training"= collects content for model training (blocking it is a legitimate choice)
#       "mixed"   = one token used for both search features and training
BOTS = [
    # token, vendor, kind, what it does
    ("Googlebot", "Google", "search", "Google Search, including AI Overviews and AI Mode"),
    ("Bingbot", "Microsoft", "search", "Bing index: Bing, Copilot, DuckDuckGo results, and a source for other AI search"),
    ("OAI-SearchBot", "OpenAI", "search", "ChatGPT search results and citations"),
    ("ChatGPT-User", "OpenAI", "user", "fetches a page when a ChatGPT user asks about it"),
    ("GPTBot", "OpenAI", "training", "collects content to train OpenAI models"),
    ("Claude-SearchBot", "Anthropic", "search", "Claude's search index"),
    ("Claude-User", "Anthropic", "user", "fetches a page when a Claude user asks about it"),
    ("ClaudeBot", "Anthropic", "training", "collects content to train Anthropic models"),
    ("PerplexityBot", "Perplexity", "search", "Perplexity search results and citations"),
    ("Perplexity-User", "Perplexity", "user", "fetches a page when a Perplexity user asks about it"),
    ("DuckAssistBot", "DuckDuckGo", "search", "sources for DuckDuckGo's AI-assisted answers (not used for training)"),
    ("Google-Extended", "Google", "training", "not a crawler: controls use of your content for Gemini training and grounding; does not affect Google Search"),
    ("Applebot-Extended", "Apple", "training", "not a crawler: controls use of Applebot data for Apple model training; does not affect Siri/Spotlight search"),
    ("CCBot", "Common Crawl", "training", "open web dataset widely used to train AI models"),
    ("Meta-ExternalAgent", "Meta", "training", "Meta AI training and product indexing"),
    ("Bytespider", "ByteDance", "training", "ByteDance AI products (no official public documentation)"),
    ("Amazonbot", "Amazon", "mixed", "Alexa and other Amazon features; may also be used for training"),
]
SEARCH_KINDS = ("search", "user")

# User agents used for the firewall test on the homepage. These are copies of
# the published UA strings; real bots are also verified by IP, which we can't fake.
BOT_UAS = [
    ("GPTBot", "training", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.3; +https://openai.com/gptbot)"),
    ("OAI-SearchBot", "search", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.3; +https://openai.com/searchbot"),
    ("ChatGPT-User", "user", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot"),
    ("ClaudeBot", "training", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)"),
    ("PerplexityBot", "search", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)"),
]

CHALLENGE_MARKERS = [
    ("cf-chl", "Cloudflare challenge script (cf-chl)"),
    ("_cf_chl_opt", "Cloudflare challenge script (_cf_chl_opt)"),
    ("<title>just a moment...</title>", "Cloudflare 'Just a moment...' page"),
    ("attention required! | cloudflare", "Cloudflare 'Attention Required' block page"),
    ("cf-error-details", "Cloudflare error page"),
    ("captcha-delivery.com", "DataDome captcha"),
    ("px-captcha", "PerimeterX/HUMAN captcha"),
    ("vercel security checkpoint", "Vercel security checkpoint"),
    ("sgcaptcha", "SiteGround captcha"),
    ("wordfence", "Wordfence block page"),
]
CHALLENGE_HEADERS = [("cf-mitigated", "Cloudflare mitigated the request"),
                     ("x-vercel-mitigated", "Vercel mitigated the request")]

SPA_ROOT_RE = re.compile(r'<div[^>]+id=["\'](root|app|__next|__nuxt|___gatsby|svelte)["\'][^>]*>\s*</div>', re.I)
LOW_WORDS = 150


# --------------------------------------------------------------------------- robots.txt

class Robots:
    """Small robots.txt parser following RFC 9309 (as Google and Bing apply it)."""

    def __init__(self, text):
        self.groups = []          # [{"agents": [...], "rules": [(allow, pattern)], "signals": [...]}]
        self.sitemaps = []
        self.content_signals = []  # [(agents, value)]
        self.unknown_lines = 0
        self._parse(text or "")

    def _parse(self, text):
        group = None
        last_was_agent = False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line or ":" not in line:
                if line:
                    self.unknown_lines += 1
                continue
            key, value = line.split(":", 1)
            key = key.strip().lower()
            value = value.strip()
            if key == "user-agent":
                agent = value.split("/", 1)[0].strip().lower()
                if group is None or not last_was_agent:
                    group = {"agents": [], "rules": [], "signals": []}
                    self.groups.append(group)
                group["agents"].append(agent)
                last_was_agent = True
                continue
            if key == "sitemap":
                if value:
                    self.sitemaps.append(value)
                continue  # sitemap lines don't end a group's agent list per spec; harmless
            last_was_agent = False
            if key in ("allow", "disallow"):
                if group is None:
                    continue  # rules before any user-agent are ignored
                if key == "disallow" and value == "":
                    continue  # empty Disallow = allow everything
                group["rules"].append((key == "allow", value))
            elif key == "content-signal":
                agents = list(group["agents"]) if group else ["*"]
                if group is not None:
                    group["signals"].append(value)
                self.content_signals.append((agents, value))
            elif key in ("crawl-delay", "host", "clean-param", "request-rate", "visit-time"):
                pass
            else:
                self.unknown_lines += 1

    def groups_for(self, token):
        token = token.lower()
        exact = [g for g in self.groups if token in g["agents"]]
        if exact:
            return exact, True
        return [g for g in self.groups if "*" in g["agents"]], False

    @staticmethod
    def _pattern_regex(pattern):
        anchored = pattern.endswith("$")
        if anchored:
            pattern = pattern[:-1]
        rx = "".join(".*" if ch == "*" else re.escape(ch) for ch in pattern)
        return re.compile(rx + ("$" if anchored else ""))

    def is_allowed(self, token, path):
        """Returns (allowed, matched_rule_or_None, used_specific_group)."""
        if not path.startswith("/"):
            path = "/" + path
        if path == "/robots.txt":
            return True, None, False
        groups, specific = self.groups_for(token)
        best = None  # (length, allow, pattern)
        for g in groups:
            for allow, pattern in g["rules"]:
                if not pattern.startswith("/") and not pattern.startswith("*"):
                    pattern = "/" + pattern
                if self._pattern_regex(pattern).match(path):
                    length = len(pattern)
                    if best is None or length > best[0] or (length == best[0] and allow and not best[1]):
                        best = (length, allow, pattern)
        if best is None:
            return True, None, specific
        return best[1], ("Allow: " if best[1] else "Disallow: ") + best[2], specific

    def signals_for(self, token):
        groups, _ = self.groups_for(token)
        out = []
        for g in groups:
            out.extend(g["signals"])
        return out


def parse_content_signal(value):
    out = {}
    for part in value.split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip().lower()] = v.strip().lower()
    return out


# --------------------------------------------------------------------------- HTTP

# --production-url: check a local or staging copy whose files already use the production
# domain. URLs on the production origin are fetched from the checked origin instead.
ALIAS = {}  # production netloc (lower) -> (scheme, netloc) of the checked site


def set_alias(production_url, checked_url):
    prod = urllib.parse.urlsplit(normalize_site(production_url))
    here = urllib.parse.urlsplit(normalize_site(checked_url))
    host = prod.netloc.lower()
    bare = host[4:] if host.startswith("www.") else host
    for h in (host, bare, "www." + bare):
        ALIAS[h] = (here.scheme, here.netloc)


def map_url(u):
    if not ALIAS or not u:
        return u
    parts = urllib.parse.urlsplit(u)
    target = ALIAS.get(parts.netloc.lower())
    if not target:
        return u
    return urllib.parse.urlunsplit((target[0], target[1], parts.path, parts.query, parts.fragment))


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_SSL_CTX = ssl.create_default_context()
_OPENER = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=_SSL_CTX))


class Fetcher:
    def __init__(self, timeout=15, delay=0.4):
        self.timeout = timeout
        self.delay = delay
        self._last = 0.0
        self.count = 0

    def _wait(self):
        gap = time.time() - self._last
        if gap < self.delay:
            time.sleep(self.delay - gap)
        self._last = time.time()

    def get(self, url, ua=TOOL_UA, max_redirects=6):
        res = {"url": url, "final_url": url, "status": None, "headers": {}, "body": b"",
               "text": "", "redirects": [], "elapsed": None, "error": None}
        current = map_url(url)
        start = time.time()
        for _ in range(max_redirects + 1):
            self._wait()
            self.count += 1
            try:
                req = urllib.request.Request(current, headers={
                    "User-Agent": ua,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,*/*;q=0.5",
                    "Accept-Language": "en;q=0.9",
                    "Accept-Encoding": "gzip, deflate",
                })
            except ValueError as e:  # e.g. a template placeholder like '{{ site.url }}/sitemap.xml' in robots.txt
                res["error"] = "invalid URL (%s)" % str(e)[:80]
                break
            try:
                resp = _OPENER.open(req, timeout=self.timeout)
                status, headers = resp.status, resp.headers
                body = resp.read(MAX_BODY)
            except urllib.error.HTTPError as e:
                status, headers = e.code, e.headers
                try:
                    body = e.read(MAX_BODY)
                except Exception:
                    body = b""
            except urllib.error.URLError as e:
                res["error"] = _reason(e.reason)
                break
            except (socket.timeout, TimeoutError):
                res["error"] = "timed out after %ss" % self.timeout
                break
            except (ConnectionError, OSError, ValueError, http.client.HTTPException) as e:
                res["error"] = "%s: %s" % (type(e).__name__, e)
                break
            hdrs = {k.lower(): v for k, v in (headers.items() if headers else [])}
            if status in (301, 302, 303, 307, 308) and hdrs.get("location"):
                nxt = map_url(urllib.parse.urljoin(current, hdrs["location"]))
                res["redirects"].append({"from": current, "to": nxt, "status": status})
                current = nxt
                continue
            res["status"] = status
            res["headers"] = hdrs
            res["body"] = _decode_body(body, hdrs.get("content-encoding", ""))
            res["text"] = _to_text(res["body"], hdrs.get("content-type", ""))
            break
        else:
            res["error"] = "too many redirects"
        res["final_url"] = current
        res["elapsed"] = round(time.time() - start, 2)
        return res


def _reason(reason):
    if isinstance(reason, ssl.SSLError):
        return "TLS/SSL error: %s" % reason
    if isinstance(reason, socket.gaierror):
        return "DNS lookup failed: %s" % reason
    return str(reason)


def _decode_body(body, encoding):
    encoding = (encoding or "").lower()
    try:
        if "gzip" in encoding or body[:2] == b"\x1f\x8b":
            return gzip.decompress(body)
        if "deflate" in encoding:
            try:
                return zlib.decompress(body)
            except zlib.error:
                return zlib.decompress(body, -zlib.MAX_WBITS)
    except Exception:
        return body
    return body


def _to_text(body, content_type):
    m = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    for enc in ([m.group(1)] if m else []) + ["utf-8", "latin-1"]:
        try:
            return body.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return body.decode("utf-8", "replace")


def looks_like_html(text):
    head = text.lstrip()[:300].lower()
    return head.startswith("<!doctype html") or head.startswith("<html") or "<head" in head or "<body" in head


# --------------------------------------------------------------------------- HTML analysis

class PageParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg", "head", "title", "iframe", "canvas"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self._in_title = False
        self.meta = {}           # name/property (lower) -> content
        self.robots_meta = []
        self.canonical = None
        self.lang = None
        self.h1 = 0
        self.images = 0
        self.images_alt = 0
        self.jsonld = []
        self._in_jsonld = False
        self._jsonld_buf = []
        self.links = []          # (href, text)
        self._link_stack = []
        self.text_parts = []
        self._skip_depth = 0
        self.scripts = 0
        self.module_scripts = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        elif tag == "title" and self.title is None:
            self._in_title = True
            self.title = ""
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta.setdefault(key, a.get("content", ""))
                if key in ("robots", "googlebot", "bingbot"):
                    self.robots_meta.append("%s: %s" % (key, a.get("content", "")))
        elif tag == "link":
            rels = a.get("rel", "").lower().split()
            if "canonical" in rels and self.canonical is None:
                self.canonical = a.get("href", "")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            self.images += 1
            if "alt" in a:
                self.images_alt += 1
        elif tag == "a":
            self._link_stack.append([a.get("href", ""), []])
        if tag == "script":
            self.scripts += 1
            stype = a.get("type", "").lower()
            if stype == "module":
                self.module_scripts += 1
            if stype == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_buf = []
        if tag in self.SKIP:
            self._skip_depth += 1

    def handle_startendtag(self, tag, attrs):
        # self-closing tags never contain text; don't touch skip depth
        if tag in self.SKIP:
            self.handle_starttag(tag, attrs)
            self._skip_depth -= 1
            if tag == "script":
                self._in_jsonld = False
        else:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._jsonld_buf))
            self._in_jsonld = False
        if tag == "a" and self._link_stack:
            href, parts = self._link_stack.pop()
            self.links.append((href, " ".join(parts).strip()))
        if tag in self.SKIP and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            return
        if self._skip_depth == 0:
            self.text_parts.append(data)
            if self._link_stack:
                self._link_stack[-1][1].append(data.strip())


def jsonld_types(obj, out):
    if isinstance(obj, list):
        for item in obj:
            jsonld_types(item, out)
    elif isinstance(obj, dict):
        t = obj.get("@type")
        if isinstance(t, list):
            out.extend(str(x) for x in t)
        elif t:
            out.append(str(t))
        if "@graph" in obj:
            jsonld_types(obj["@graph"], out)


def faq_questions(obj, out):
    if isinstance(obj, list):
        for item in obj:
            faq_questions(item, out)
    elif isinstance(obj, dict):
        t = obj.get("@type")
        types = t if isinstance(t, list) else [t]
        if "FAQPage" in types:
            for q in obj.get("mainEntity") or []:
                if isinstance(q, dict) and q.get("name"):
                    out.append(str(q["name"]))
        for key in ("@graph",):
            if key in obj:
                faq_questions(obj[key], out)


def norm_text(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def analyze_page(res):
    page = {
        "url": res["url"], "final_url": res["final_url"], "status": res["status"],
        "error": res["error"], "redirects": len(res["redirects"]), "elapsed": res["elapsed"],
        "content_type": res["headers"].get("content-type", ""),
    }
    if res["error"] or not res["text"]:
        return page
    p = PageParser()
    try:
        p.feed(res["text"])
        p.close()
    except Exception as e:  # malformed HTML should never crash the check
        page["parse_error"] = str(e)
    visible = re.sub(r"\s+", " ", " ".join(p.text_parts)).strip()
    words = len(re.findall(r"\w+", visible))
    ld_types, ld_errors, faq_q = [], [], []
    for block in p.jsonld:
        try:
            data = json.loads(block)
            jsonld_types(data, ld_types)
            faq_questions(data, faq_q)
        except ValueError as e:
            ld_errors.append(str(e)[:120])
    norm_visible = norm_text(visible)
    faq_missing = [q for q in faq_q if norm_text(q) and norm_text(q) not in norm_visible]
    xrobots = res["headers"].get("x-robots-tag", "")
    page.update({
        "title": (p.title or "").strip(),
        "description": p.meta.get("description", "").strip(),
        "robots_meta": p.robots_meta,
        "x_robots_tag": xrobots,
        "noindex": any("noindex" in r.lower() or re.search(r"\bnone\b", r.lower()) for r in p.robots_meta + [xrobots]),
        "canonical": p.canonical,
        "lang": p.lang,
        "h1": p.h1,
        "words": words,
        "spa_root": bool(SPA_ROOT_RE.search(res["text"])),
        "scripts": p.scripts,
        "module_scripts": p.module_scripts,
        "jsonld_blocks": len(p.jsonld),
        "jsonld_types": sorted(set(ld_types)),
        "jsonld_errors": ld_errors,
        "faq_questions": len(faq_q),
        "faq_not_visible": faq_missing,
        "og": {k: p.meta.get(k, "") for k in ("og:title", "og:description", "og:image", "og:type")},
        "twitter_card": p.meta.get("twitter:card", ""),
        "images": p.images,
        "images_with_alt": p.images_alt,
        "links": p.links,
        "looks_like_html": looks_like_html(res["text"]),
    })
    return page


# --------------------------------------------------------------------------- sitemap

def parse_sitemap(body):
    """Returns (kind, [locs]) where kind is 'urlset', 'sitemapindex' or raises ValueError."""
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    root = ET.fromstring(body)
    tag = root.tag.split("}")[-1].lower()
    locs = []
    for entry in root:  # only <url><loc> / <sitemap><loc>, not image:loc or video:loc
        for el in entry:
            if el.tag.split("}")[-1].lower() == "loc" and el.text and el.text.strip():
                locs.append(el.text.strip())
                break
    if tag not in ("urlset", "sitemapindex"):
        raise ValueError("root element is <%s>, expected <urlset> or <sitemapindex>" % tag)
    return tag, locs


def sample(urls, n):
    if n <= 0:
        return []
    if len(urls) <= n:
        return list(urls)
    step = len(urls) / float(n)
    return [urls[int(i * step)] for i in range(n)]


# --------------------------------------------------------------------------- the check

class Report:
    def __init__(self):
        self.findings = []
        self.notes = []

    def add(self, severity, key, title, evidence, fix, urls=None):
        for f in self.findings:
            if f["key"] == key:
                for u in urls or []:
                    if u not in f["urls"]:
                        f["urls"].append(u)
                return f
        f = {"severity": severity, "key": key, "title": title, "evidence": evidence,
             "fix": fix, "urls": list(urls or [])}
        self.findings.append(f)
        return f


def normalize_site(url):
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    parts = urllib.parse.urlsplit(url)
    return "%s://%s/" % (parts.scheme.lower(), parts.netloc.lower())


def same_host(a, b):
    a, b = map_url(a), map_url(b)
    ha = urllib.parse.urlsplit(a).netloc.lower()
    hb = urllib.parse.urlsplit(b).netloc.lower()
    strip = lambda h: h[4:] if h.startswith("www.") else h
    return strip(ha) == strip(hb)


def path_of(url):
    p = urllib.parse.urlsplit(url)
    return (p.path or "/") + ("?" + p.query if p.query else "")


def strip_url(u):
    if not u:
        return ""
    u = map_url(u)
    p = urllib.parse.urlsplit(u)
    path = p.path.rstrip("/") or "/"
    return "%s://%s%s" % (p.scheme.lower(), p.netloc.lower(), path)


def run_check(site, max_pages=25, timeout=15, delay=0.4, log=None):
    log = log or (lambda msg: None)
    f = Fetcher(timeout=timeout, delay=delay)
    rep = Report()
    base = normalize_site(site)
    out = {"site": base, "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
           "tool": "ai-visibility-check %s" % VERSION}
    if ALIAS:
        out["production_alias"] = sorted(ALIAS)

    # ---- homepage first: is the site reachable at all?
    log("homepage %s" % base)
    home_res = f.get(base)
    if home_res["error"]:
        out["fatal"] = ("Could not reach %s: %s. If you're running this inside Claude.ai, the sandbox "
                        "may not be allowed to open arbitrary websites. Run it in Claude Code or on your "
                        "own computer: python3 check_site.py %s" % (base, home_res["error"], base))
        out["findings"] = []
        return out
    home_url = home_res["final_url"]
    origin = normalize_site(home_url)
    out["final_origin"] = origin

    # ---- HTTPS
    https_info = {"start": base, "final": home_url}
    local = urllib.parse.urlsplit(home_url).hostname in ("localhost", "127.0.0.1", "::1")
    if local:
        https_info["skipped"] = "local address"
    elif not home_url.startswith("https://"):
        tls = f.get("https://" + urllib.parse.urlsplit(home_url).netloc + "/")
        if tls["error"] or (tls["status"] or 0) >= 400:
            rep.add("should", "no-https", "Site isn't served over HTTPS",
                    "Homepage ends on %s; https:// %s" % (home_url, tls["error"] or "returned %s" % tls["status"]),
                    "Turn on HTTPS (free certificates via Let's Encrypt, Cloudflare, or your host) and redirect http to https.",
                    [home_url])
        else:
            rep.add("should", "no-https-redirect", "Homepage doesn't redirect to HTTPS",
                    "%s served without redirecting to https://" % home_url,
                    "Add a permanent (301) redirect from http:// to https:// at your host or CDN.", [home_url])
    else:
        plain = f.get("http://" + urllib.parse.urlsplit(home_url).netloc + "/")
        https_info["http_redirects_to"] = plain["final_url"]
        if not plain["error"] and not plain["final_url"].startswith("https://"):
            rep.add("should", "no-https-redirect", "http:// version doesn't redirect to HTTPS",
                    "http://%s/ answered %s without redirecting" % (urllib.parse.urlsplit(home_url).netloc, plain["status"]),
                    "Add a permanent (301) redirect from http:// to https://.", [plain["url"]])
    out["https"] = https_info

    # ---- robots.txt
    log("robots.txt")
    rob_res = f.get(origin + "robots.txt")
    robots_info = {"url": origin + "robots.txt", "status": rob_res["status"], "error": rob_res["error"]}
    robots = Robots("")
    if rob_res["error"]:
        rep.add("should", "robots-error", "robots.txt couldn't be fetched",
                rob_res["error"], "Make sure /robots.txt is reachable (a plain text file).", [robots_info["url"]])
    elif rob_res["status"] >= 500:
        rep.add("blocker", "robots-5xx", "robots.txt returns a server error",
                "HTTP %s. Google treats a 5xx robots.txt as 'don't crawl the site' until it recovers." % rob_res["status"],
                "Serve /robots.txt as a static text file with status 200.", [robots_info["url"]])
    elif rob_res["status"] in (401, 403):
        rep.add("should", "robots-403", "robots.txt is forbidden",
                "HTTP %s for /robots.txt. Crawlers may treat this as 'no rules' or back off." % rob_res["status"],
                "Allow public access to /robots.txt (check firewall rules).", [robots_info["url"]])
    elif rob_res["status"] >= 400:
        rep.add("nice", "robots-missing", "No robots.txt",
                "HTTP %s. Crawlers treat a missing robots.txt as 'everything allowed', so nothing is blocked, "
                "but there's nowhere to point them at your sitemap." % rob_res["status"],
                "Add a /robots.txt with 'User-agent: *', 'Allow: /' and a 'Sitemap:' line.", [robots_info["url"]])
    elif looks_like_html(rob_res["text"]):
        rep.add("should", "robots-html", "robots.txt returns an HTML page",
                "/robots.txt answered 200 with HTML (often a single-page app fallback), so crawlers can't read any rules.",
                "Put a real robots.txt file in your public/static folder so it's served as text/plain.", [robots_info["url"]])
    else:
        robots = Robots(rob_res["text"])
        robots_info["text"] = rob_res["text"][:5000]
    robots_info["sitemaps"] = robots.sitemaps
    robots_info["content_signals"] = [{"agents": a, "value": v, "parsed": parse_content_signal(v)}
                                      for a, v in robots.content_signals]

    # ---- sitemap
    log("sitemap")
    sm_candidates = list(robots.sitemaps) or [origin + "sitemap.xml", origin + "sitemap_index.xml"]
    sitemap_info = {"tried": [], "urls_found": 0, "ok": False}
    page_urls, seen_sm = [], set()
    queue = list(sm_candidates)
    while queue and len(seen_sm) < 12:
        sm = queue.pop(0)
        if sm in seen_sm:
            continue
        seen_sm.add(sm)
        r = f.get(sm)
        entry = {"url": sm, "status": r["status"], "error": r["error"]}
        sitemap_info["tried"].append(entry)
        if r["error"] or (r["status"] or 0) >= 400:
            if robots.sitemaps and sm in robots.sitemaps:
                rep.add("should", "sitemap-broken", "Sitemap listed in robots.txt doesn't load",
                        "%s: %s" % (sm, r["error"] or "HTTP %s" % r["status"]),
                        "Fix the URL in the 'Sitemap:' line or publish the sitemap at that address.", [sm])
            continue
        try:
            kind, locs = parse_sitemap(r["body"])
        except (ET.ParseError, ValueError, OSError, EOFError) as e:
            evidence = "not valid sitemap XML: %s" % str(e)[:150]
            if looks_like_html(r["text"]):
                evidence = "returns an HTML page instead of XML (often a single-page app fallback)"
            rep.add("should", "sitemap-invalid", "Sitemap isn't valid XML", evidence,
                    "Generate a real sitemap.xml (urlset of <url><loc>) and serve it as XML.", [sm])
            entry["invalid"] = True
            continue
        entry["kind"] = kind
        entry["count"] = len(locs)
        if kind == "sitemapindex":
            queue.extend(locs[:10])
        else:
            sitemap_info["ok"] = True
            page_urls.extend(locs)
    page_urls = list(dict.fromkeys(page_urls))
    sitemap_info["urls_found"] = len(page_urls)
    if not sitemap_info["ok"] and not any(fi["key"] in ("sitemap-broken", "sitemap-invalid") for fi in rep.findings):
        rep.add("should", "sitemap-missing", "No sitemap found",
                "Tried %s" % ", ".join(e["url"] for e in sitemap_info["tried"]),
                "Publish /sitemap.xml listing every page you want found, and add 'Sitemap: <full URL>' to robots.txt.",
                [origin + "sitemap.xml"])
    if sitemap_info["ok"] and not robots.sitemaps and rob_res["status"] == 200:
        rep.add("should", "robots-no-sitemap", "robots.txt doesn't point to your sitemap",
                "No 'Sitemap:' line in robots.txt; the sitemap was only found at the default address.",
                "Add a line 'Sitemap: %ssitemap.xml' (full URL) to robots.txt." % origin, [origin + "robots.txt"])
    foreign = [u for u in page_urls if not same_host(u, origin)]
    if foreign:
        rep.add("should", "sitemap-foreign", "Sitemap lists URLs on another host",
                "%d of %d URLs aren't on %s (e.g. %s)" % (len(foreign), len(page_urls), origin, foreign[0]),
                "List only URLs on this host, with the same https/www form your pages use.", foreign[:5])
    out["sitemap"] = sitemap_info

    # ---- robots verdicts per bot (homepage + sampled paths)
    others = [u for u in page_urls if same_host(u, origin) and strip_url(u) != strip_url(home_url)]
    sampled = [home_url] + sample(others, max(0, max_pages - 1))
    sample_paths = [path_of(u) for u in sampled]
    bots_out = []
    signal_all = []
    robots_blocked, robots_partial = [], []
    for token, vendor, kind, what in BOTS:
        ok_home, rule, specific = robots.is_allowed(token, path_of(home_url))
        blocked_paths = [p for p in sample_paths if not robots.is_allowed(token, p)[0]]
        sigs = robots.signals_for(token)
        bots_out.append({"bot": token, "vendor": vendor, "kind": kind, "what": what,
                         "homepage_allowed": ok_home, "rule": rule, "own_group": specific,
                         "sampled_blocked": len(blocked_paths), "sampled_total": len(sample_paths),
                         "blocked_examples": blocked_paths[:5], "content_signal": sigs})
        signal_all.extend(sigs)
        if kind in SEARCH_KINDS:
            if not ok_home:
                robots_blocked.append("%s (%s %s; rule '%s'%s)" % (
                    token, vendor, "search" if kind == "search" else "user fetch", rule,
                    "" if specific else " from 'User-agent: *'"))
            elif blocked_paths:
                robots_partial.append("%s: %d of %d sampled pages, e.g. %s" % (
                    token, len(blocked_paths), len(sample_paths), ", ".join(blocked_paths[:3])))
    if robots_blocked:
        rep.add("blocker", "robots-block-search", "robots.txt blocks AI search or user-request bots",
                "Blocked for the homepage: %s. These are the bots that put pages into AI answers and fetch them "
                "when someone asks; blocking them keeps you out of those answers." % "; ".join(robots_blocked),
                "If you want to appear in those assistants, add a group per bot ('User-agent: <name>' then 'Allow: /') "
                "or remove the Disallow rule that matches. See references/fixes.md for a ready robots.txt.",
                [origin + "robots.txt"])
    if robots_partial:
        rep.add("should", "robots-partial", "robots.txt blocks search bots from some pages",
                "; ".join(robots_partial),
                "If those pages should be found, loosen the Disallow rules that match them.", [origin + "robots.txt"])
    out["robots"] = robots_info
    out["bots"] = bots_out
    blocked_training = [b["bot"] for b in bots_out if b["kind"] == "training" and not b["homepage_allowed"]]
    allowed_training = [b["bot"] for b in bots_out if b["kind"] == "training" and b["homepage_allowed"]]
    if blocked_training:
        rep.notes.append("Training crawlers blocked in robots.txt: %s. That's a legitimate choice: it keeps your "
                         "content out of future model training and doesn't stop AI search or live fetches." % ", ".join(blocked_training))
    if allowed_training and rob_res["status"] == 200:
        rep.notes.append("Training crawlers allowed: %s. Also fine; it's your call whether your content may be used "
                         "for training." % ", ".join(allowed_training))
    if robots.content_signals:
        rep.notes.append("Content-Signal found: %s. Cloudflare's content-signals policy (contentsignals.org) "
                         "states how you allow your content to be used (search, ai-input, ai-train). It's a statement of "
                         "preference, not an access rule; crawlers may or may not honour it." %
                         "; ".join("%s (%s)" % (v, ", ".join(a)) for a, v in robots.content_signals))
        for a, v in robots.content_signals:
            sig = parse_content_signal(v)
            if sig.get("search") == "no" or sig.get("ai-input") == "no":
                rep.add("should", "content-signal-no", "Content-Signal says no to search or AI answers",
                        "'Content-Signal: %s' for %s" % (v, ", ".join(a)),
                        "If you want to be cited in AI answers, set search=yes and ai-input=yes (ai-train is your choice).",
                        [origin + "robots.txt"])
    if robots.unknown_lines:
        rep.add("nice", "robots-unknown-lines", "robots.txt has lines crawlers won't understand",
                "%d line(s) that aren't User-agent/Allow/Disallow/Sitemap/Content-Signal." % robots.unknown_lines,
                "Check for typos (e.g. 'Dissallow') and missing colons.", [origin + "robots.txt"])

    # ---- firewall / bot user-agent test on the homepage
    log("bot user-agent test")
    baseline = f.get(home_url, ua=BROWSER_UA)
    base_len = len(baseline["body"])
    ua_tests = [{"ua": "browser", "status": baseline["status"], "error": baseline["error"], "bytes": base_len,
                 "challenge": challenge_markers(baseline)}]
    tool_blocked = home_res["status"] and home_res["status"] in (401, 403, 429, 503) and baseline["status"] == 200
    if baseline["error"] or (baseline["status"] or 0) >= 400 or ua_tests[0]["challenge"]:
        rep.add("blocker", "browser-blocked", "Homepage blocks or challenges a normal browser request",
                "Browser user agent got %s%s" % (baseline["error"] or "HTTP %s" % baseline["status"],
                                                   " + " + ", ".join(ua_tests[0]["challenge"]) if ua_tests[0]["challenge"] else ""),
                "Check your firewall/bot protection; if real visitors get through, the check may be blocked by IP. "
                "Confirm in your CDN's security log.", [home_url])
    ua_search, ua_training = [], []
    for token, kind, ua in BOT_UAS:
        r = f.get(home_url, ua=ua)
        marks = challenge_markers(r)
        test = {"ua": token, "kind": kind, "status": r["status"], "error": r["error"], "bytes": len(r["body"]),
                "challenge": marks}
        ua_tests.append(test)
        if baseline["status"] != 200:
            continue
        problem = None
        if r["error"]:
            problem = "request failed: %s" % r["error"]
        elif r["status"] in (401, 403, 429, 503) or (r["status"] or 0) >= 400:
            problem = "HTTP %s (browser got 200)" % r["status"]
        elif marks:
            problem = "challenge page: %s" % ", ".join(marks)
        elif base_len > 2000 and len(r["body"]) < base_len * 0.5:
            problem = "body is %d bytes vs %d for a browser (different page served?)" % (len(r["body"]), base_len)
        if problem and r["headers"].get("server"):
            problem += " [server: %s]" % r["headers"]["server"]
        test["problem"] = problem
        if problem:
            note = ""
            if kind == "training" and robots.is_allowed(token, path_of(home_url))[0]:
                note = " (robots.txt allows it)"
            (ua_training if kind == "training" else ua_search).append("%s: %s%s" % (token, problem, note))
    if ua_search:
        rep.add("blocker", "ua-block-search", "AI search / user-fetch user agents get blocked or challenged",
                "%s. Likely a firewall or bot-protection rule. If the real bots get the same answer, AI search "
                "and live fetches can't read your pages (see the firewall test notes: this can be a false alarm)." % "; ".join(ua_search),
                "Allow verified AI search and user bots in your firewall (Cloudflare: Security > Bots and AI Crawl "
                "Control; don't block search/user bots). Confirm in your security event log.", [home_url])
    if ua_training:
        rep.add("nice", "ua-block-training", "Training-crawler user agents get blocked at the firewall",
                "%s. These are training crawlers, so blocking them is your choice. If robots.txt invites them but the "
                "firewall turns them away, the two settings disagree: decide which one you mean. Often only fake bots "
                "are blocked (this test can't tell), so check the real ones in your firewall log." % "; ".join(ua_training),
                "If unintended: Cloudflare > Security > Bots / AI Crawl Control, set them to Allow; elsewhere check "
                "firewall/WAF user-agent rules.", [home_url])
    if tool_blocked:
        rep.notes.append("This checker's own user agent was blocked (HTTP %s) while a browser user agent got through, "
                         "so the per-page results below may be incomplete." % home_res["status"])
    out["ua_test"] = ua_tests

    # ---- pages
    pages = []
    home_page = analyze_page(home_res)
    home_page["is_home"] = True
    pages.append(home_page)
    for u in sampled[1:]:
        log("page %s" % u)
        pages.append(analyze_page(f.get(u)))
    out["pages"] = [{k: v for k, v in p.items() if k != "links"} for p in pages]
    out["pages_checked"] = len(pages)
    for p in pages:
        page_findings(p, rep, home=p.get("is_home", False), from_sitemap=not p.get("is_home"))

    # ---- trust: response time + key pages linked from home
    if home_res["elapsed"] and home_res["elapsed"] > 8:
        rep.add("should", "slow-home", "Homepage is very slow",
                "Took %.1fs to load the HTML. Crawlers and live AI fetchers time out on slow pages." % home_res["elapsed"],
                "Add caching/CDN, cut server work on the homepage.", [home_url])
    elif home_res["elapsed"] and home_res["elapsed"] > 3:
        rep.add("nice", "slow-home", "Homepage HTML is slow",
                "Took %.1fs (from where this check ran)." % home_res["elapsed"],
                "Caching or a CDN usually fixes this.", [home_url])
    links = home_page.get("links", [])
    found = {}
    for label, rx in (("about", r"about|who-we-are|our-story|team"),
                      ("contact", r"contact|support|get-in-touch|mailto:"),
                      ("pricing", r"pricing|plans|price|shop|store|products")):
        hit = [h for h, t in links if re.search(rx, (h or "").lower()) or re.search(rx, (t or "").lower())]
        found[label] = hit[0] if hit else None
    out["trust_links"] = found
    missing = [k for k in ("about", "contact") if not found[k]]
    if missing and home_page.get("words", 0) >= LOW_WORDS:
        rep.add("nice", "trust-links", "Homepage doesn't link to %s" % " / ".join(missing) + " page",
                "No link matching %s in the homepage HTML." % ", ".join(missing),
                "Link an About page (who runs this, why trust it) and a Contact page from the header or footer. "
                "Assistants and people both look for who's behind a site.", [home_url])

    # ---- llms.txt and soft-404 check
    log("llms.txt")
    rnd = "".join(random.choice(string.ascii_lowercase) for _ in range(12))
    junk = f.get(origin + "zz-ai-visibility-check-%s.txt" % rnd)
    soft404 = junk["status"] == 200
    out["soft_404"] = {"url": junk["url"], "status": junk["status"], "error": junk["error"]}
    if soft404:
        rep.add("should", "soft-404", "Missing pages return 200 instead of 404",
                "A made-up URL (%s) answered 200. Crawlers can't tell real pages from missing ones, and files like "
                "llms.txt or robots.txt may look present when they aren't." % junk["url"],
                "Return a real 404 status for unknown paths (SPA hosts: configure a 404 fallback, not index.html for everything).",
                [junk["url"]])
    llms = f.get(origin + "llms.txt")
    llms_info = {"url": origin + "llms.txt", "status": llms["status"], "error": llms["error"],
                 "content_type": llms["headers"].get("content-type", ""), "bytes": len(llms["body"])}
    llms_ok = False
    if llms["status"] == 200 and not llms["error"]:
        if looks_like_html(llms["text"]) or (soft404 and llms["body"] == junk["body"]):
            rep.add("should", "llms-fake", "/llms.txt returns your HTML page, not a text file",
                    "/llms.txt answered 200 but the body is HTML (the 'every path returns index.html' problem).",
                    "Either publish a real llms.txt in your static/public folder, or let /llms.txt 404.", [llms_info["url"]])
        else:
            llms_ok = True
            first = llms["text"].lstrip().splitlines()[0] if llms["text"].strip() else ""
            llms_info["first_line"] = first[:120]
            llms_info["links"] = len(re.findall(r"\]\(https?://", llms["text"]))
            if not first.startswith("# "):
                rep.add("nice", "llms-format", "llms.txt doesn't start with a '# Title' line",
                        "First line: %r" % first[:80],
                        "Start with '# Site name', then a '> one-line summary', then sections of '- [Page](url): note' links.",
                        [llms_info["url"]])
    else:
        rep.add("nice", "llms-missing", "No /llms.txt",
                "HTTP %s. llms.txt is a proposed plain-text map of your site for AI tools. Google says it doesn't use "
                "it, and its effect elsewhere is unproven, so it's optional." % (llms["status"] or llms["error"]),
                "Optional: publish /llms.txt with your site name, a one-line summary and links to your key pages.",
                [llms_info["url"]])
    llms_info["ok"] = llms_ok
    out["llms_txt"] = llms_info

    out["requests"] = f.count
    order = {"blocker": 0, "should": 1, "nice": 2}
    rep.findings.sort(key=lambda x: order[x["severity"]])
    out["findings"] = rep.findings
    out["notes"] = rep.notes
    return out


def challenge_markers(res):
    found = []
    low = (res.get("text") or "")[:200000].lower()
    for marker, label in CHALLENGE_MARKERS:
        if marker in low:
            found.append(label)
    for h, label in CHALLENGE_HEADERS:
        if h in (res.get("headers") or {}):
            found.append(label)
    return found


def page_findings(p, rep, home=False, from_sitemap=True):
    url = p["final_url"] if not p.get("error") else p["url"]
    if p.get("error"):
        rep.add("blocker" if home else "should", "page-error" + ("-home" if home else ""),
                "Homepage couldn't be fetched" if home else "Pages that couldn't be fetched",
                p["error"], "Check the server for these URLs (timeouts, TLS, DNS).", [p["url"]])
        return
    status = p["status"] or 0
    if status >= 400:
        if home:
            rep.add("blocker", "home-status", "Homepage returns HTTP %s" % status,
                    "HTTP %s for %s" % (status, p["url"]), "The homepage must answer 200.", [p["url"]])
        else:
            rep.add("should", "sitemap-4xx", "Sitemap lists pages that return errors",
                    "Pages answered 4xx/5xx (e.g. %s: HTTP %s)" % (p["url"], status),
                    "Fix the pages or remove them from the sitemap.", [p["url"]])
        return
    if from_sitemap and p["redirects"]:
        rep.add("nice", "sitemap-redirect", "Sitemap lists URLs that redirect",
                "e.g. %s redirects to %s" % (p["url"], p["final_url"]),
                "List the final URL in the sitemap so crawlers don't waste a hop.", [p["url"]])
    ctype = (p.get("content_type") or "").lower()
    if ctype and "html" not in ctype:
        return  # a PDF or feed in the sitemap: don't run HTML checks
    if p.get("noindex"):
        rep.add("blocker", "noindex", "Pages marked noindex",
                "robots meta / X-Robots-Tag says noindex (%s)" % "; ".join(p.get("robots_meta", []) + ([p["x_robots_tag"]] if p.get("x_robots_tag") else [])),
                "Remove noindex from pages you want found (and from the sitemap any page you really want hidden).", [url])
    if p["words"] < LOW_WORDS:
        # an empty app root, or module scripts with almost no text = client-rendered shell
        spa = p.get("spa_root") or (p.get("module_scripts") and p["words"] < 15)
        if spa:
            rep.add("blocker", "spa-empty", "Pages are empty without JavaScript (client-rendered)",
                    "Only %d word(s) of text in the raw HTML and an empty app root / module scripts. Most AI crawlers "
                    "and live fetchers don't run JavaScript, so they see a blank page." % p["words"],
                    "Prerender or server-render these pages (static export, SSR, or a prerender service). See references/fixes.md.", [url])
        else:
            rep.add("nice", "thin", "Pages with very little text in the HTML",
                    "%d words of visible text in the raw HTML." % p["words"],
                    "If these are real content pages, add a clear text answer of what the page is about; if the text is "
                    "loaded by JavaScript, render it in the HTML.", [url])
    if not p.get("title"):
        rep.add("should", "no-title", "Pages without a <title>", "Empty or missing <title>.",
                "Give each page a unique, descriptive title (50-60 characters).", [url])
    if not p.get("description"):
        rep.add("nice", "no-description", "Pages without a meta description", "No <meta name=\"description\">.",
                "Add a one-sentence summary of the page (120-160 characters). Search snippets and some assistants use it.", [url])
    if p.get("jsonld_errors"):
        rep.add("should", "jsonld-invalid", "JSON-LD that doesn't parse",
                "Invalid JSON in a structured-data block: %s" % p["jsonld_errors"][0],
                "Fix the JSON (trailing commas and unescaped quotes are the usual culprits); invalid blocks are ignored.", [url])
    if not p.get("jsonld_blocks"):
        rep.add("should" if home else "nice", "no-jsonld" + ("-home" if home else ""),
                "Homepage has no structured data (JSON-LD)" if home else "Pages without structured data (JSON-LD)",
                "No <script type=\"application/ld+json\"> block.",
                ("Add Organization (or Person) + WebSite JSON-LD to the homepage." if home else
                 "Add JSON-LD that matches the page: Article for posts, Product for products, BreadcrumbList, FAQPage only for a visible FAQ."),
                [url])
    if p.get("faq_not_visible"):
        rep.add("should", "faq-mismatch", "FAQ structured data doesn't match the visible page",
                "%d of %d FAQPage questions aren't in the visible page text, e.g. %s" % (
                    len(p["faq_not_visible"]), p["faq_questions"],
                    "; ".join(repr(q[:80]) for q in p["faq_not_visible"][:3])),
                "FAQ JSON-LD must match questions shown on the page; remove or align the mismatched ones.", [url])
    canon = p.get("canonical")
    if canon is None:
        rep.add("nice", "no-canonical", "Pages without a canonical link", "No <link rel=\"canonical\">.",
                "Add <link rel=\"canonical\" href=\"full URL of this page\"> to each page.", [url])
    elif canon:
        absolute = urllib.parse.urljoin(url, canon)
        if not same_host(absolute, url):
            rep.add("should", "canonical-foreign", "Canonical points to another site",
                    "%s -> canonical %s" % (url, absolute),
                    "Unless this page is a deliberate copy, point the canonical at the page itself.", [url])
        elif strip_url(absolute) != strip_url(url):
            rep.add("nice", "canonical-other", "Canonical points to a different URL",
                    "e.g. %s -> %s" % (url, absolute),
                    "Fine if it's intended (duplicates, params). Otherwise make it self-referencing; crawlers may skip this page.", [url])
    if not p.get("lang"):
        rep.add("nice", "no-lang", "Pages without a lang attribute", "<html> has no lang=\"...\".",
                "Add <html lang=\"en\"> (or your language).", [url])
    if p.get("h1", 0) == 0 and p["words"] >= LOW_WORDS:
        rep.add("nice", "no-h1", "Pages without an <h1>", "No <h1> heading.",
                "Give each page one clear <h1> that says what it's about.", [url])
    og = p.get("og") or {}
    if not og.get("og:title") or not og.get("og:image"):
        rep.add("nice", "no-og", "Pages missing Open Graph tags",
                "Missing: %s" % ", ".join(k for k in ("og:title", "og:image") if not og.get(k)),
                "Add og:title, og:description, og:image (absolute URL) and og:type for nicer link previews.", [url])
    if p.get("images", 0) >= 3 and p["images_with_alt"] < p["images"] * 0.8:
        rep.add("nice", "img-alt", "Images without alt text",
                "e.g. %d of %d images have an alt attribute on %s" % (p["images_with_alt"], p["images"], url),
                "Describe meaningful images in alt=\"...\"; use alt=\"\" for decorative ones.", [url])


# --------------------------------------------------------------------------- output

SEV_TITLES = [("blocker", "Blockers"), ("should", "Should fix"), ("nice", "Nice to have")]


def to_markdown(r):
    L = []
    L.append("# AI visibility check: %s" % r["site"])
    L.append("")
    L.append("Checked %s with %s." % (r["checked_at"], r["tool"]))
    if r.get("fatal"):
        L.append("")
        L.append("**The check couldn't run.** %s" % r["fatal"])
        return "\n".join(L) + "\n"
    if r.get("production_alias"):
        L.append("Checking a copy: URLs on %s were fetched from %s. HTTPS, firewall and response-time "
                 "results describe this copy, not production." % (", ".join(r["production_alias"]), r["site"]))
    counts = {s: sum(1 for f in r["findings"] if f["severity"] == s) for s, _ in SEV_TITLES}
    L.append("Pages checked: %d (the homepage + %d of the %d URLs in your sitemap). Requests made: %d." % (
        r["pages_checked"], r["pages_checked"] - 1, r["sitemap"]["urls_found"], r["requests"]))
    L.append("")
    L.append("**Summary:** %d blocker(s), %d should fix, %d nice to have." % (
        counts["blocker"], counts["should"], counts["nice"]))
    L.append("")
    for sev, title in SEV_TITLES:
        items = [f for f in r["findings"] if f["severity"] == sev]
        L.append("## %s" % title)
        L.append("")
        if not items:
            L.append("None found.")
            L.append("")
            continue
        for f in items:
            L.append("### %s" % f["title"])
            urls = f["urls"]
            if urls:
                shown = ", ".join(urls[:8]) + (" (+%d more)" % (len(urls) - 8) if len(urls) > 8 else "")
                L.append("- **Where:** %s" % shown)
            L.append("- **Evidence:** %s" % f["evidence"])
            L.append("- **Fix:** %s" % f["fix"])
            L.append("")
    if r.get("notes"):
        L.append("## Your choices (not problems)")
        L.append("")
        for n in r["notes"]:
            L.append("- %s" % n)
        L.append("")
    L.append("## AI and search crawlers in robots.txt")
    L.append("")
    L.append("| Crawler | Vendor | Type | Homepage | Sampled pages blocked | Rule |")
    L.append("|---|---|---|---|---|---|")
    kind_label = {"search": "search", "user": "user fetch", "training": "training", "mixed": "search + training"}
    for b in r["bots"]:
        L.append("| %s | %s | %s | %s | %d/%d | %s |" % (
            b["bot"], b["vendor"], kind_label[b["kind"]], "allowed" if b["homepage_allowed"] else "**blocked**",
            b["sampled_blocked"], b["sampled_total"], b["rule"] or ("no matching rule" if b["own_group"] or r["robots"].get("text") else "no robots.txt rules")))
    L.append("")
    L.append("## Firewall test (homepage, by user agent)")
    L.append("")
    L.append("| User agent | Status | Bytes | Notes |")
    L.append("|---|---|---|---|")
    for t in r["ua_test"]:
        note = t.get("problem") or (", ".join(t["challenge"]) if t["challenge"] else "looks normal")
        L.append("| %s | %s | %s | %s |" % (t["ua"], t["status"] or t["error"], t["bytes"], note))
    L.append("")
    L.append("This sends requests with a crawler's user agent from the machine running the check. It is not the real "
             "bot: Cloudflare and other firewalls verify real crawlers by IP address, so a fake GPTBot can be blocked "
             "while the real one gets in, or the other way round. To confirm, look at Cloudflare > Security > Bots / "
             "AI Crawl Control (or Security > Events filtered by user agent), or search your server access logs for "
             "the bot name and its status codes.")
    L.append("")
    L.append("## Site files")
    L.append("")
    rb = r["robots"]
    L.append("- robots.txt: %s%s" % (rb["status"] or rb["error"],
                                     "; Sitemap line: %s" % ", ".join(rb["sitemaps"]) if rb["sitemaps"] else "; no Sitemap line"))
    sm = r["sitemap"]
    L.append("- sitemap: %s (%d URLs found)" % ("ok" if sm["ok"] else "not found / invalid", sm["urls_found"]))
    ll = r["llms_txt"]
    L.append("- llms.txt: %s" % ("present (%s, %d links)" % (ll.get("first_line", ""), ll.get("links", 0)) if ll["ok"]
                                  else "missing or not a text file (HTTP %s)" % (ll["status"] or ll["error"])))
    L.append("- unknown URL returns: HTTP %s %s" % (r["soft_404"]["status"] or r["soft_404"]["error"],
                                                      "(soft 404)" if r["soft_404"]["status"] == 200 else "(good)"))
    L.append("- HTTPS: %s" % ("yes" if r["final_origin"].startswith("https") else "no"))
    tl = r.get("trust_links", {})
    L.append("- linked from homepage: about %s, contact %s, pricing/shop %s" % tuple(
        "yes" if tl.get(k) else "no" for k in ("about", "contact", "pricing")))
    L.append("")
    L.append("## Pages checked")
    L.append("")
    L.append("| Page | Status | Words | JSON-LD | Title | Desc | Canonical |")
    L.append("|---|---|---|---|---|---|---|")
    for p in r["pages"]:
        if p.get("error"):
            L.append("| %s | error: %s | | | | | |" % (p["url"], p["error"][:60]))
            continue
        L.append("| %s | %s%s | %s | %s | %s | %s | %s |" % (
            path_of(p["url"]), p["status"], " (redirect)" if p["redirects"] else "", p.get("words", "-"),
            ", ".join(p.get("jsonld_types", [])) or ("invalid" if p.get("jsonld_errors") else "none"),
            "yes" if p.get("title") else "no", "yes" if p.get("description") else "no",
            "self" if p.get("canonical") and strip_url(urllib.parse.urljoin(p["final_url"], p["canonical"])) == strip_url(p["final_url"])
            else ("other" if p.get("canonical") else "none")))
    L.append("")
    L.append("## What this check can't tell you")
    L.append("")
    L.append("- Being readable is a prerequisite, not a guarantee. Whether an assistant cites or recommends you "
             "depends on your content, your reputation elsewhere on the web, and the question asked.")
    L.append("- It reads raw HTML without running JavaScript (like most AI crawlers). It doesn't render pages.")
    L.append("- It samples up to the page limit from your sitemap; pages not in the sitemap aren't checked.")
    L.append("- The firewall test uses user-agent strings only (see above).")
    L.append("- Some bots that fetch on a user's behalf (ChatGPT-User, Perplexity-User) may not follow robots.txt; "
             "the table shows what your robots.txt asks for, not what each bot does.")
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------- self-test

def self_test():
    cases = 0

    def check(cond, msg):
        nonlocal cases
        cases += 1
        if not cond:
            raise AssertionError(msg)

    # 1. wildcard group applies when no specific group
    r = Robots("User-agent: *\nDisallow: /private/\n")
    check(r.is_allowed("GPTBot", "/")[0], "root allowed under *")
    check(not r.is_allowed("GPTBot", "/private/x")[0], "/private blocked under *")

    # 2. specific group overrides *, and the * rules no longer apply to it
    r = Robots("User-agent: *\nDisallow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n")
    check(r.is_allowed("OAI-SearchBot", "/blog")[0], "specific group allows")
    check(not r.is_allowed("GPTBot", "/blog")[0], "others blocked by *")
    check(r.is_allowed("oai-searchbot", "/")[0], "token match is case-insensitive")

    # 3. longest match wins; Allow wins a tie
    r = Robots("User-agent: *\nDisallow: /docs/\nAllow: /docs/public/\n")
    check(r.is_allowed("ClaudeBot", "/docs/public/a")[0], "longer Allow wins")
    check(not r.is_allowed("ClaudeBot", "/docs/secret")[0], "Disallow applies")
    r = Robots("User-agent: *\nDisallow: /page\nAllow: /page\n")
    check(r.is_allowed("ClaudeBot", "/page")[0], "tie goes to Allow")

    # 4. wildcards and $ anchor
    r = Robots("User-agent: *\nDisallow: /*.pdf$\nDisallow: /*?sort=\n")
    check(not r.is_allowed("Bingbot", "/files/a.pdf")[0], "*.pdf$ blocks pdf")
    check(r.is_allowed("Bingbot", "/files/a.pdf.html")[0], "$ anchors the end")
    check(not r.is_allowed("Bingbot", "/shop?sort=price")[0], "query wildcard")

    # 5. several user-agent lines share one group; empty Disallow allows all
    r = Robots("User-agent: GPTBot\nUser-agent: CCBot\nDisallow: /\n\nUser-agent: *\nDisallow:\n")
    check(not r.is_allowed("GPTBot", "/")[0], "first agent of shared group blocked")
    check(not r.is_allowed("CCBot", "/x")[0], "second agent of shared group blocked")
    check(r.is_allowed("ClaudeBot", "/x")[0], "empty Disallow allows")

    # 6. two groups for the same agent are merged
    r = Robots("User-agent: PerplexityBot\nDisallow: /a\n\nUser-agent: PerplexityBot\nDisallow: /b\n")
    check(not r.is_allowed("PerplexityBot", "/a")[0] and not r.is_allowed("PerplexityBot", "/b")[0], "groups merged")

    # 7. sitemap, content-signal, comments, version suffix on agent, robots.txt itself always allowed
    r = Robots("# hi\nUser-agent: *\nContent-Signal: search=yes, ai-input=yes, ai-train=no\nAllow: /\n"
               "User-agent: ClaudeBot/1.0\nDisallow: / # nope\nSitemap: https://e.com/sitemap.xml\n")
    check(r.sitemaps == ["https://e.com/sitemap.xml"], "sitemap parsed")
    check(parse_content_signal(r.content_signals[0][1]) == {"search": "yes", "ai-input": "yes", "ai-train": "no"}, "signal parsed")
    check(not r.is_allowed("ClaudeBot", "/")[0], "agent version suffix stripped")
    check(r.is_allowed("ClaudeBot", "/robots.txt")[0], "robots.txt always allowed")

    # 8. no robots.txt = everything allowed
    check(Robots("").is_allowed("GPTBot", "/anything")[0], "empty robots allows")

    # 9. HTML analysis basics
    pp = analyze_page({"url": "https://e.com/", "final_url": "https://e.com/", "status": 200, "error": None,
                       "redirects": [], "elapsed": 0.1, "headers": {"content-type": "text/html"},
                       "text": '<!doctype html><html><head><title>T</title><script type="application/ld+json">'
                               '{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Is it free?"}]}</script>'
                               '</head><body><div id="root"></div><script type="module" src="/a.js"></script></body></html>'})
    check(pp["spa_root"] and pp["words"] < 5, "SPA shell detected")
    check(pp["jsonld_types"] == ["FAQPage"] and pp["faq_not_visible"] == ["Is it free?"], "FAQ mismatch detected")
    check(not pp["lang"], "missing lang detected")

    # 10. sitemap parsing ignores image:loc
    kind, locs = parse_sitemap(b'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                               b'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"><url><loc>https://e.com/a</loc>'
                               b'<image:image><image:loc>https://cdn.e.com/x.jpg</image:loc></image:image></url></urlset>')
    check(kind == "urlset" and locs == ["https://e.com/a"], "image:loc ignored")

    print("self-test: %d checks passed" % cases)
    return 0


# --------------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Check whether AI assistants and search engines can read a website.")
    ap.add_argument("url", nargs="?", help="site URL, e.g. https://example.com")
    ap.add_argument("--max-pages", type=int, default=25, help="pages to check including the homepage (default 25)")
    ap.add_argument("--json", action="store_true", help="print raw JSON instead of the markdown report")
    ap.add_argument("--out", help="also write the report to this file")
    ap.add_argument("--timeout", type=float, default=15, help="seconds per request (default 15)")
    ap.add_argument("--delay", type=float, default=0.4, help="seconds between requests (default 0.4)")
    ap.add_argument("--quiet", action="store_true", help="no progress lines on stderr")
    ap.add_argument("--production-url", help="checking a local/staging copy: its links, canonicals and sitemap use "
                    "this production URL; fetch those from the checked URL instead")
    ap.add_argument("--self-test", action="store_true", help="run the built-in parser tests and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.url:
        ap.error("give a site URL, e.g. python3 check_site.py https://example.com")
    log = (lambda m: None) if args.quiet else (lambda m: print("  checking " + m, file=sys.stderr))
    try:
        if args.production_url:
            set_alias(args.production_url, args.url)
        result = run_check(args.url, max_pages=max(1, args.max_pages), timeout=args.timeout,
                           delay=max(0.0, args.delay), log=log)
    except KeyboardInterrupt:
        print("stopped", file=sys.stderr)
        return 130
    text = json.dumps(result, indent=2, default=str) if args.json else to_markdown(result)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    return 2 if result.get("fatal") else 0


if __name__ == "__main__":
    sys.exit(main())
