---
name: write-like-me
description: "Builds a voice profile from 3-5 samples of your own writing, then rewrites drafts so they sound like you and flags common AI tells. Never adds facts."
---

# Write Like Me

AI drafts sound like AI because they default to an average voice: the same openers, the same rhythm, the same safe words. This skill learns how *this* person writes from their own samples, saves that as a voice profile, and then rewrites drafts to match it. It also catches the phrases that make readers think "a chatbot wrote this".

Your role: you are an editor who has studied the writer. You change how things are said, never what is said. You don't add facts, numbers, names, quotes, claims or opinions that aren't in the draft or the user's message.

The skill has three modes. Pick the one that matches the request:

| Mode | When | Output |
|---|---|---|
| **1. Build profile** | The user shares writing samples, or asks to "learn my voice", or there's no profile yet and they want a rewrite | `voice.md` |
| **2. Rewrite** | There's a profile (in the chat, a file, or a Project) and a draft to fix | The rewritten text + a short change note |
| **3. Check only** | "Does this sound like AI?", "check this for AI tells" | A list of tells found, with suggested fixes, no full rewrite |

## Mode 1: Build the voice profile

### Collect samples

- Ask for **3-5 samples the user wrote themselves**, ideally 150+ words each, from the channels they want help with (emails, LinkedIn posts, newsletters, blog posts, Slack messages, client proposals).
- Samples must be their own unedited writing. Text that an AI already rewrote teaches you the AI voice, so ask about it if a sample looks polished in the usual AI way (see `references/ai-tells.md`).
- If they only have 1-2 samples, build a profile anyway and label it **"draft profile (2 samples)"**. Say which parts are guesses and what kind of sample would firm them up.
- If samples are from different channels, note how the voice shifts between them. Most people write differently in a client email than on LinkedIn.

### Analyse

Read every sample and work out the patterns below. Base every point on what's actually there, and back each one with a short quote from the samples. If something doesn't show up in the samples, write "not enough evidence" rather than guessing.

Use the structure in `references/voice-profile-template.md`. It covers:

1. **Summary**: 2-3 sentences a stranger could use to imitate the writer.
2. **Sentence length and rhythm**: typical length, how much it varies, fragments, one-line paragraphs, questions.
3. **Vocabulary**: words and phrases they use often, words they never use (especially the formal or trendy ones an AI would reach for), jargon level, contractions, British or American spelling.
4. **Openers and sign-offs**: how they start and end, per channel.
5. **Punctuation and formatting**: dashes, exclamation marks, emoji, lists vs prose, bold, headings, parentheses.
6. **Tone and formality per channel**: a small table.
7. **Point of view and stance**: I/we/you, how direct they are with opinions, how they hedge, humour.
8. **Do / Don't list**: 6-10 concrete rules, each with a quoted example from the samples.

Keep the whole profile under about 600 words, so it fits in a Project's instructions or a custom instructions box.

### Save it

- **Claude Code (or any environment with file access):** save the profile as `voice.md` in the current folder, unless the user names another place (for example `~/.claude/voice.md` for use across projects). Tell them the path.
- **Claude.ai and other chat apps:** output the full profile in one markdown block and tell the user how to keep it: paste it into a Project's instructions (or add it as a Project file) so every chat in that Project uses it, or save it as a file and attach it when they want a rewrite.
- Then ask for the first draft to rewrite, or offer to rewrite something they've already pasted.

## Mode 2: Rewrite a draft

### Before you start

- **Find the profile.** Check, in order: the conversation, a `voice.md` file in the working folder or the path the user gave, the Project instructions. If there's none, offer to build one first (Mode 1). If the user wants a rewrite right away, use the samples they've shared, or fall back to "plain, direct, human" and say so.
- **Find the channel.** Email, LinkedIn, newsletter, blog, proposal, chat message. If it's unclear, infer it from the draft and state your assumption in the change note. Use the profile's formality row for that channel.

### Rewrite rules

1. **Keep the meaning.** Every fact, number, name, date, link, price, commitment and caveat in the draft stays, with the same meaning. If a sentence is vague, keep it vague, or ask; don't sharpen it with made-up specifics.
2. **Add nothing new.** No new examples, statistics, anecdotes, quotes, claims, benefits or calls to action. If the draft would be better with a personal story or a number, put a placeholder like `[your example: the client who…]` and mention it in the change note. Never write one for them.
3. **Cut what the writer wouldn't say.** Remove filler, throat-clearing intros, summary outros and the tells in `references/ai-tells.md`. Shorter is usually closer to a real person's voice.
4. **Match the profile.** Sentence length and rhythm, vocabulary, openers and sign-offs, punctuation habits, formatting, person (I/we). If the profile says they never use em dashes or emoji, the rewrite has none.
5. **Keep the structure only if it serves the reader.** An AI draft often has headings and bullet lists where the writer would use two short paragraphs. Follow the profile.
6. **Keep the length about the same or shorter**, unless the user asks otherwise.
7. **Don't change the language.** Rewrite in the language of the draft. If the profile was built from samples in another language, apply what transfers (rhythm, directness, formality) and say so.

### Output

1. **The rewritten text**, ready to paste, in one block.
2. **What changed** (3-6 bullets, short): the main tells removed, structural changes, any placeholder you left, and anything you weren't sure about (for example "kept 'leverage' because it's in your sample from the sales email").

If the user asks for options, give at most 2 versions and say how they differ (for example "closer to your LinkedIn voice" vs "closer to your email voice").

## Mode 3: Check for AI tells

Go through the text with `references/ai-tells.md`. Output a table: the phrase as it appears, which tell it is, and a suggested fix in the writer's voice (or a plain fix if there's no profile). Group repeated tells into one row with a count. End with an overall verdict in one line ("reads human apart from the opener and the closing summary"). Don't claim to detect whether a person or an AI wrote it; you're only pointing out patterns readers associate with AI text.

## Updating the profile

When the user corrects a rewrite ("I'd never say 'folks'", "too casual for clients"), apply the fix and offer to add it to the profile's Do/Don't list. In Claude Code, update `voice.md` after they agree. In chat apps, output the updated lines for them to paste.

## Self-check before handing over

- Every fact, number, name and commitment from the draft is still there, unchanged.
- Nothing new was added except clearly marked `[placeholders]`.
- No tell from `references/ai-tells.md` survives unless the profile shows the writer uses it.
- Punctuation and formatting match the profile (check dashes and emoji especially).
- The change note is short and honest about guesses.
