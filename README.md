# Grizzly Skills

Nine free skills for everyday work, made by Roman Likhachev ([Grizzly Templates](https://www.grizzlytemplates.com/claude-skills)). Each one does a single job well, follows clear rules (no invented names, dates or prices) and asks when something is missing instead of guessing.

| Skill | What it does | Ask something like |
|---|---|---|
| `weekly-review` | Runs a 15-minute weekly review: look back, pick only 3 priorities, block time for them, park the rest. | "Let's do my weekly review." |
| `just-start` | For a task you keep putting off: a first step under 5 minutes, a 25-minute block with a clear stopping point and an if-then for what usually stops you. | "I keep avoiding my tax paperwork." |
| `meeting-notes-to-notion` | Turns a transcript or rough notes into a summary, decisions, action items with owners and dates, open questions and a follow-up email. Can add the actions to Notion if you have the Notion connector. | "Here are my meeting notes, pull out the action items." |
| `ops-inbox` | Turns a customer request email or chat (order, booking, service job) into a structured order, flags missing or risky details and drafts the reply. | "Turn this email into an order." |
| `write-like-me` | Builds a voice profile from 3-5 samples of your writing, then rewrites drafts so they sound like you and flags common AI tells. Never adds facts. | "Make this draft sound like me." |
| `content-repurposer` | Turns one post, newsletter or transcript into a carousel, thread, newsletter section, Reel script and captions, using only the source. | "Repurpose this blog post for Instagram and LinkedIn." |
| `tauko-flashcards` | Builds a checked flashcard course on any topic, quizzes you with spaced repetition and exports to Anki. | "Make flashcards to learn Spanish travel phrases." |
| `notion-template-builder` | Designs a Notion system (databases, relations, views, dashboard, sample rows) from a plain description, then builds it with the Notion connector or gives you a build sheet. | "Build me a Notion CRM for a freelance designer." |
| `ai-visibility-check` | Checks whether ChatGPT, Claude, Perplexity and search engines can read a website: AI bots in robots.txt, firewall blocks, JavaScript-only pages, sitemap, schema and llms.txt. | "Can AI assistants read example.com?" |

**No Claude?** `ai-visibility-check` also runs in the browser, free: [grizzlytemplates.com/ai-visibility/check](https://www.grizzlytemplates.com/ai-visibility/check). For every page and the fixes written for you (robots.txt, llms.txt, structured data per page), there's the [AI Visibility Report](https://www.grizzlytemplates.com/ai-visibility-report).

## How to use

Install the plugin, then ask for the task in normal words. The right skill loads on its own. If it doesn't, mention the skill by name.

**Claude Code:**

```
/plugin marketplace add ralihachev/grizzly-skills
/plugin install grizzly-skills@grizzly-skills
```

**Other agents (Codex, Cursor and others that read SKILL.md), via [skills.sh](https://skills.sh):**

```
npx skills add ralihachev/grizzly-skills
```

**Claude.ai and the desktop app:** install Grizzly Skills from the plugin directory, or download a single skill as a zip from its page on [grizzlytemplates.com/claude-skills](https://www.grizzlytemplates.com/claude-skills) and upload it in Customize > Skills.

**ChatGPT and Gemini:** most skill pages on the site also have a version with setup steps for custom GPTs and Gems.

## What data the skills use

- The skills work on what you paste or attach in the chat. None of them sends your data anywhere on its own.
- `ai-visibility-check` runs `scripts/check_site.py`, which fetches public pages of the website you name (the home page, robots.txt, sitemap.xml, llms.txt and a sample of up to 25 pages by default), some of them with the user-agent strings of AI crawlers, to see what each crawler gets. It contacts only that website and writes a file only if you ask it to save the report.
- `tauko-flashcards` runs `scripts/tauko_cards.py`, which saves your courses and review progress as local files in `~/.tauko` (or `$TAUKO_HOME`). It makes no network requests.
- `meeting-notes-to-notion` and `notion-template-builder` write to Notion only if you have connected the Notion connector yourself and ask them to.

## More

These are free. If you want more of the same kind of skill for paid work, there are packs for [freelance admin](https://www.grizzlytemplates.com/claude-skills-freelance-admin-pack), [small-business operations](https://www.grizzlytemplates.com/claude-skills-small-business-ops-pack) and [selling digital products](https://www.grizzlytemplates.com/claude-skills-digital-product-seller-pack). To write your own skill, try the free [Skill Builder](https://www.grizzlytemplates.com/claude-skill-builder).

Questions or a skill that misbehaves: open an issue here.

## License

Free for personal and business use. Please don't resell or repackage the skills. See [LICENSE](LICENSE).
