# AI and search crawlers

What each bot in the check does, and what blocking it changes. Checked against each vendor's own
documentation in November 2026. Vendors add and rename bots; if a user mentions one not listed
here, say so rather than guessing.

Types:
- **search**: builds an index that AI answers and search results cite. Block it and you
  disappear from that product's answers.
- **user fetch**: visits a page live because a person asked the assistant about it (pasted a
  link, asked a question that needs the page). Some of these may not follow robots.txt, because
  a human asked.
- **training**: collects content to train future models. Blocking it is a legitimate choice and
  does not affect search or citations.
- **control token**: not a crawler at all. A robots.txt name that only controls how content
  already crawled by another bot may be used.

| Token (robots.txt) | Vendor | Type | What it's for / what blocking does |
|---|---|---|---|
| Googlebot | Google | search | Google Search, including AI Overviews and AI Mode. Block it and you leave Google entirely. |
| Bingbot | Microsoft | search | Bing's index, used by Bing, Copilot and DuckDuckGo's web results; other assistants also lean on Bing results. |
| OAI-SearchBot | OpenAI | search | ChatGPT search results and citations. Blocking it removes you from ChatGPT search answers (you may still appear as a plain link). |
| ChatGPT-User | OpenAI | user fetch | Fetches a page when a ChatGPT user or a Custom GPT needs it. OpenAI says it may not follow robots.txt. Not used for training. |
| GPTBot | OpenAI | training | Collects content that may be used to train OpenAI models. Blocking it doesn't affect ChatGPT search. |
| Claude-SearchBot | Anthropic | search | Improves Claude's search results. Blocking it can keep your pages out of Claude's search answers. |
| Claude-User | Anthropic | user fetch | Fetches a page when a Claude user asks a question that needs it. |
| ClaudeBot | Anthropic | training | Collects public web content that may be used to train Anthropic models. |
| PerplexityBot | Perplexity | search | Surfaces and links sites in Perplexity answers. Perplexity says it's not used to train foundation models. |
| Perplexity-User | Perplexity | user fetch | Visits a page when a Perplexity user asks; Perplexity says it generally ignores robots.txt because a human asked. |
| DuckAssistBot | DuckDuckGo | search | Real-time sources for DuckDuckGo's AI-assisted answers. Not used for training. Opting out takes ~72 hours. |
| Google-Extended | Google | control token | Not a crawler. Disallowing it says "don't use my content for Gemini training and grounding". Google says it doesn't affect Search inclusion or ranking. |
| Applebot-Extended | Apple | control token | Not a crawler. Disallowing it opts out of Apple's foundation-model training; Applebot still crawls for Siri/Spotlight/Safari search. |
| CCBot | Common Crawl | training | Builds the open Common Crawl dataset, which many AI models are trained on. |
| Meta-ExternalAgent | Meta | training | Meta AI training and product indexing. (Meta-WebIndexer is Meta's separate search bot for Meta AI citations; meta-externalfetcher is its user-fetch bot.) |
| Bytespider | ByteDance | training | ByteDance's crawler for its AI products. No official public documentation; widely reported to be training-related and not always to respect robots.txt. |
| Amazonbot | Amazon | search + training | Alexa and other Amazon features; Amazon says it may also be used for training. Amazon also has Amzn-SearchBot (search only, not training) and Amzn-User (user fetch). |

Not checked by name, but worth knowing:
- **Applebot** (Apple's actual crawler for Siri, Spotlight, Safari suggestions). Follows Googlebot rules if it has none of its own.
- **Google-CloudVertexBot**, **GoogleOther**: other Google crawlers, not Search.
- **OAI-AdsBot**: checks landing pages of ads submitted to OpenAI.
- **Claude-Agent**: Anthropic-hosted browsers acting on a user's behalf.
- Google has said it plans to support the AIPREF training-preference signal (a `__usage_ai-training` user agent line) in 2027.

## Content-Signal

`Content-Signal: search=yes, ai-input=yes, ai-train=no` is a line from Cloudflare's content
signals policy (contentsignals.org), placed inside a robots.txt group. It states preferences:

- `search`: building a search index and showing links/snippets.
- `ai-input`: using the content as input to an AI answer (retrieval, grounding).
- `ai-train`: training or fine-tuning models.

It's a statement of terms, not an access control: it doesn't block anything, and whether each
crawler respects it is up to the crawler. Cloudflare can add it automatically for sites that use
its managed robots.txt.

## The usual sensible setups

1. **Open to everything** (most small businesses, blogs and shops that want to be found):
   `User-agent: *` + `Allow: /`, a Sitemap line, optionally
   `Content-Signal: search=yes, ai-input=yes, ai-train=yes`.
2. **Found, but not trained on**: allow everything, then add a group for the training bots with
   `Disallow: /` (GPTBot, ClaudeBot, CCBot, Google-Extended, Applebot-Extended,
   Meta-ExternalAgent, Bytespider). Search and user-fetch bots stay allowed, so citations still
   work. Optionally `Content-Signal: search=yes, ai-input=yes, ai-train=no`.
3. **Closed to AI** (e.g. paywalled publishers): block search and user bots too. Valid, but then
   AI assistants can't cite or link the site. Make sure that's the goal.

What usually goes wrong: a "block all AI bots" toggle or plugin that also blocks search bots
(OAI-SearchBot, PerplexityBot, Claude-SearchBot), or a firewall rule that challenges every
non-browser user agent.

## Sources

- OpenAI: https://developers.openai.com/api/docs/bots
- Anthropic: https://support.claude.com/en/articles/8896518
- Perplexity: https://docs.perplexity.ai/guides/bots
- Google: https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers
- Apple: https://support.apple.com/en-us/119829
- Meta: https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/
- Amazon: https://developer.amazon.com/amazonbot
- DuckDuckGo: https://duckduckgo.com/duckduckgo-help-pages/results/duckassistbot
- Common Crawl: https://commoncrawl.org/ccbot
- Content signals: https://contentsignals.org
