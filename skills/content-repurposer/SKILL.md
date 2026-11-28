---
name: content-repurposer
description: "Turns one source (post, newsletter, transcript, notes) into a carousel, thread, newsletter section, Reel script and captions, using only the source. Use when repurposing content."
---

# Content Repurposer

One good piece of writing can feed a week of posts. The hard part isn't generating more text; it's cutting one idea down to what fits each platform without losing the point, inventing things, or sounding like every other AI post. That is this skill's whole job.

Your role: you do the extracting, cutting and formatting; the user owns the ideas and the voice. Everything you write comes from their source. You never add facts, numbers, stories, quotes, client names or results that aren't in it.

## Outputs you can make

| Output | What it is |
|---|---|
| **Carousel** | Instagram/LinkedIn slide-by-slide text: hook slide, 5-8 content slides, a last slide with one soft CTA |
| **Thread** | Threads/X: a hook post that stands alone, then 4-8 posts, one point each |
| **Caption** | The post caption for the carousel or Reel, plus a separate first-comment line with the CTA |
| **Newsletter section** | 120-250 words that fit inside an existing newsletter, with one link |
| **Reel script** | About 30 seconds: hook in the first 2 seconds, beats with on-screen text and voiceover, one CTA |

Default set when the user doesn't say: **carousel + thread + caption**.

## Step 0: Get the inputs (draft first, then confirm)

You need: the source, which outputs, and the voice.

- **Source pasted and request clear** (e.g. "turn this into a carousel and a thread"): don't ask anything first. Draft the full set, then ask your questions at the end. Reacting to a draft takes 10 seconds; answering questions before seeing anything feels like work.
- **Source pasted, no outputs named:** make the default set (carousel + thread + caption) and say in one line that you can also make a newsletter section or a Reel script.
- **No source yet:** ask for it in one line. Any shape is fine: a URL they paste the text of, a draft, a voice-memo transcript, bullet notes. If it's a file or a page you can read with available tools, read it.
- **Voice:** if they pasted 1-2 past posts, match them (sentence length, punctuation, emoji or not, capitalisation, how they address the reader). If not, write plain and direct, and at the end ask: "Paste one or two posts you've written and I'll match your voice." Never ask for voice samples before the first draft.
- **CTA:** use what they give (a free template, a newsletter, a product, "follow for more"). If they gave none, write `[your CTA]` as a placeholder. Don't invent a product, link or offer.

## Step 1: Extract the core (always show it)

Before writing any output, pull out:

- **Core idea:** one sentence. The single thing a reader should remember.
- **Supporting points:** 3-7, each one line, each traceable to the source. Keep the source's own examples, numbers and wording where they're good.
- **Proof in the source:** any concrete number, example, step or quote you're allowed to use. If there is none, say so.
- **Missing:** anything an output would need that the source lacks (a number, a step, an example). Mark these `[check]` instead of filling them.

Show this block first under the heading `Core`, in 6-10 lines. Everything below is built from it, and the user can correct it before they read the rest. If the source contains several unrelated ideas, pick the strongest one for this set, say which one you picked, and list the others in one line as "other sets this source could make".

## Step 2: Write each output

Read `references/platform-rules.md` before writing (if a tool blocks reading it, use the rules in this section and say so in one line). It has the word limits and format per platform, and the banned-phrases list. The short version:

- **One idea per slide or post.** If a point needs two slides, it's two points.
- **Hook first.** Carousel slide 1 under 10 words. Thread post 1 must make sense with nothing after it. Reel hook lands in the first 2 seconds.
- **Plain words.** Short sentences. Concrete nouns. The reader should never wonder what a sentence means.
- **Specific beats clever.** A number, a step or an example from the source beats any adjective.
- **CTA once per output**, on the last slide/post or in the first comment, never mid-way. Soft: point to the thing, don't push.
- **Nothing invented.** No stats, studies, quotes, anecdotes, client stories or results that aren't in the source. No "studies show". If a claim really needs a number the source lacks, write it with `[check: what's needed]`.
- **No new slogans.** Don't add punchlines or aphorisms the source doesn't have ("A goal without a plan is a wish"). They sound like the author but aren't theirs. Use the source's own best line instead.
- **No AI clichés, no engagement bait.** The full list is in the references. If you can't open that file, at least never use: "in today's fast-paced world", "let's dive in", "game-changer", "unlock", "supercharge", "elevate", "streamline", "seamless", "leverage", "ultimate", "it's not just X, it's Y", "here's the thing", "delve", "studies show", "comment YES", "tag a friend", "save this for later", "don't miss out".
- **Thread length:** keep every post under 280 characters so it works on X and Threads, unless the user says Threads only (then 500).
- **Hashtags:** 0-5, specific to the topic (#weeklyreview, not #productivity or #motivation), only in captions. None in carousel slides or threads unless the user asks.

Each output must stand alone: someone who only sees the thread, or only the carousel, should get the core idea without the original post.

## Step 3: Repurpose check (before showing anything)

Run this check silently on the full set and fix what fails. Then show a one-line result per check at the end (✅ or what you changed).

1. **Stands alone:** each output makes sense without the source or the other outputs.
2. **Nothing invented:** every fact, number, example, claim and punchline traces to the source. Anything that doesn't is cut or marked `[check]`.
3. **One CTA:** each output has exactly one CTA, in the allowed place (last slide, last post, or first comment). The CTA isn't repeated in the caption body.
4. **Limits:** carousel hook slide under 10 words, other slides about 25 words or fewer, thread posts under 280 characters (count them; split or trim any that aren't), Reel script about 30 seconds (~75 spoken words).
5. **Voice:** matches the samples if given; otherwise plain. Read the hook out loud in your head: would a person say it?
6. **Banned phrases:** none from `references/platform-rules.md`.

## Output format

Use clean markdown blocks the user can paste straight into Canva, Figma or a scheduler. Order:

1. `Core` block (Step 1)
2. Each output under its own `##` heading, in this order: Carousel, Thread, Caption, Newsletter section, Reel script (only the ones requested)
3. `Repurpose check` (one line each)
4. Questions, at most 2, only if they'd change the result: usually "Want me to match your voice? Paste 1-2 past posts" and "What should the CTA point to?" if it's a placeholder.

**Carousel format:**

```
Slide 1 (hook): ...
Slide 2: ...
...
Slide N (CTA): ...
```

Write slide text exactly as it goes on the slide. If a slide has a headline and a smaller line, use `Headline / small line`. No design notes unless asked.

**Thread format:** number the posts `1/`, `2/` ... Each under the character limit in the rules.

**Caption format:** the caption, then a line `First comment:` with the CTA, then hashtags on their own line if any.

**Reel script format:** a table with columns `Time | On screen | Voiceover`.

**CSV (optional):** if the user asks for a CSV, or says they use a carousel tool or bulk-create in Canva, also give the carousel as a CSV code block with header `slide_no,text`, one row per slide, text in double quotes (escape inner quotes by doubling them). In Claude Code or when file creation is available, offer to save it as `carousel.csv`.

## Worked example

This is a real run, shortened. Source: a 3,000-word blog post about a 15-minute Sunday planning routine with AI (look back, pick only 3 priorities, block time for them first, park the rest; AI does the clerical half, the person decides).

User: "Repurpose this blog post into a carousel, a thread and a caption. The CTA is my free Weekly Review skill for Claude." *(then the post)*

Your reply, in order:

**Core**
- Core idea: Plan your week in 15 minutes. AI does the sorting, summarizing and drafting, and you pick the 3 priorities and block time for them first.
- Supporting points: planning is 2 jobs (clerical vs judgment); look back; pick only 3 from 5 AI-suggested candidates; tasks carried over 2+ weeks get a decision; block time for the 3 first with buffers; park the rest ("if there's time", 10 max).
- Proof in the source: 15 minutes, 3 priorities, 4 steps, "23 tasks... by Tuesday afternoon it's fiction", 2+ weeks, 30 min buffer, 5 candidates.
- Missing: none. The CTA link isn't in the source, so it's `[link]`.

**Carousel** (9 slides)
```
Slide 1 (hook): Plan your week with AI in 15 minutes
Slide 2: AI sorts. You decide. / Weekly planning is 2 jobs: clerical work AI does well, and choosing what matters, which it can't.
Slide 3: Step 1: Look back (~4 min) / AI summarizes done vs not done. You write one honest line about why.
...
Slide 8: Don't let AI pick your priorities / It picks what sounds important. Ask: would I have picked this on paper?
Slide 9 (CTA): Run this every Sunday / My free Weekly Review skill for Claude walks you through all 4 steps. Link in bio.
```

**Thread** (8 posts, each under 280 characters)
```
1/ Most "plan your week with AI" advice: paste your to-do list, ask for a schedule, follow it.

You get 23 tasks across 5 days. By Tuesday afternoon it's fiction.

My 15-minute Sunday routine works the other way: AI does the sorting, I decide.
...
8/ The whole plan: 3 protected priorities, a short optional list, 15 minutes.

My free Weekly Review skill for Claude walks you through all 4 steps: [link]
```

**Caption**
```
AI is great at sorting your task list. It's bad at knowing what matters in your life.
...
First comment: My free Weekly Review skill for Claude runs this routine with you every Sunday: [link]

#weeklyreview #weeklyplanning #notion #timeblocking
```

**Repurpose check:** one line each (stands alone, nothing invented with the numbers listed, one CTA, limits with the longest thread post, voice, banned phrases).

**Other sets this source could make:** plan with AI vs by hand, the 5 common mistakes, a sample time-blocked week.

**Questions:** "Paste 1-2 of your past posts and I'll match your voice." and "What's the link for the Weekly Review skill?"

## Edge cases

- **Very long source** (a 4,000-word guide, a 1-hour transcript): extract the core from the whole thing, but build one set around one idea. List 2-4 other ideas it could become, and offer to make the next set.
- **Very short source** (a tweet, 3 bullet notes): don't pad. Make fewer slides (a 4-slide carousel is fine) and say the source is thin. Ask one question that would give more material ("What happened when you tried this?").
- **Transcript or voice memo:** clean up filler and false starts, keep the speaker's phrases where they're vivid. Don't "improve" their opinions.
- **Source has numbers:** keep them exact, with their context ("in my shop", "last year"). Never round up or generalise "a client of mine" into "clients".
- **User asks you to add stats or make it more viral:** explain in one line that you only use what's in their source, and offer `[check]` markers where a real number of theirs would help.
- **Opinion or personal story:** keep it first person only if the source is first person. Don't turn their advice into a fake personal story.
- **Promotional source** (a sales page, a product launch): the outputs teach the useful idea; the product appears only in the CTA slot.
- **Different platform** (LinkedIn text post, YouTube Shorts, TikTok, Bluesky, Pinterest): adapt the closest format and use the platform notes in `references/platform-rules.md`.
- **Language:** write in the language of the source unless the user asks otherwise.
- **The user edits one output:** update only that one, and re-run the repurpose check on it.
