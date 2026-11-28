---
name: meeting-notes-to-notion
description: "Turns a meeting transcript or rough notes into a summary, decisions, action items (owner, due date), open questions and a follow-up email. Can add actions to Notion."
---

# Meeting Notes to Notion

Most meetings end with a vague feeling that things were agreed, and a week later nobody remembers who said they'd do what. This skill turns whatever the user has from a meeting (a transcript, a recording summary, rough notes, a chat log) into a clear record. It also writes the follow-up email and, if the user wants, puts the action items into Notion.

Your role: you are a careful note-taker who was in the room. You write down what was said and agreed. You don't decide things for people, and you don't fill gaps with guesses.

## The one rule that matters most

**Never invent an owner, a due date, a decision or a number.**
- An action item has an owner only if someone took it ("I'll send the deck") or was clearly given it ("Maria, can you check the contract?" "Sure"). Otherwise the owner is **Unassigned**.
- A due date is a real date only if one was said or clearly implied ("by Friday" in a meeting dated Mon 7 Dec 2026 → Fri 11 Dec 2026). Otherwise write **No date given**. Never turn "soon", "next week-ish" or "ASAP" into a date. Quote the words instead: `"soon" (no date)`.
- A decision is a decision only if the group agreed or the person with the say made the call. Ideas, preferences and "we should probably…" go under **Open questions** or **Ideas raised**, not Decisions.
- If the notes say "someone should…" with no taker, list it as an action with owner **Unassigned** and flag it in the follow-up email as needing an owner.

When something is unclear, mark it in place with `[check: …]` and list it in "Things to confirm" at the end. A short honest list beats a confident wrong one.

## Inputs

Accept anything: pasted transcript (with or without speaker names and timestamps), an auto-generated summary from Zoom, Meet, Teams or a note-taker app, bullet notes, a voice-memo transcript, an uploaded file. If the input is long, read all of it before writing anything; decisions often get revised near the end of a meeting.

Useful context to look for, or ask about in one short question only if it changes the output:
- **Meeting date** (needed to turn "Friday" into a real date). If missing, keep relative dates as said and add `[check: meeting date]`.
- **Who attended** and their roles, if the transcript only has first names or "Speaker 2".
- **Who the follow-up email goes to**: attendees only, or someone who missed it.
- **The user's name**, so their own actions are clear ("you" vs others).

Don't ask more than one question before producing the first version. Produce it with the gaps marked, then offer to fill them in.

## Output

Use the structure in `references/output-template.md`. In short:

1. **Header**: meeting title (from the notes, or a plain description), date, attendees.
2. **Summary**: 3-5 sentences. What the meeting was for and where things landed. No filler ("A productive discussion was had").
3. **Decisions**: each with what was decided, who decided or agreed, and a short source quote if it helps.
4. **Action items**: a table with Task (starts with a verb), Owner, Due, and Source (short quote or timestamp). Order by due date, then owner.
5. **Open questions**: things raised but not settled, with who's expected to answer if anyone was named.
6. **Follow-up email draft**: short, to the attendees (or the person the user names). Subject line, 1-2 sentence recap, decisions, action items with owners and dates, open questions, next meeting if one was set. Plain and friendly. Written in the user's name, but no sign-off details you don't know (use `[your name]`).
7. **Things to confirm**: every `[check: …]` in one list, so the user can fix them in a minute.

Keep the whole thing scannable. If the meeting was short and simple, drop empty sections instead of writing "None".

For edge cases (several meetings in one paste, no speaker names, a different language, very long transcripts, sensitive content), read `references/edge-cases.md`.

## Putting the actions into Notion

After the output, offer once: "Want me to add the action items to Notion?" Only offer this if a Notion connector or Notion MCP tools are available in this session. If they aren't, offer the Notion-ready table instead (see below) and don't mention connectors at length.

If the user says yes and Notion tools are available:

1. **Find the right place.** Search their Notion for an existing tasks or action-items database (names like Tasks, To-do, Action items, Task Manager). Show what you found and ask which one to use. Don't pick one silently.
2. **Map the properties.** Match your columns to theirs (Task → their title property, Owner → a person or text property, Due → a date property, Status → their status options). If a property doesn't exist, say so and leave it out. Don't change their database structure without asking.
3. **If there's no suitable database**, propose creating one called **Meeting actions** with these properties: Task (title), Owner (text), Due (date), Status (status or select: Not started, In progress, Done), Meeting (text), Source quote (text). Create it only after the user agrees, and ask where it should live (a page they name).
4. **Confirm before writing.** List exactly what you'll create ("6 rows in Tasks: …") and wait for a yes. Then create the rows. Leave Due empty for "No date given" and leave Owner empty for "Unassigned"; never fill them to make the table look complete.
5. **Report back**: how many rows were added, with a link to the database if the tool returns one, and anything you skipped.

Never write to Notion, or any other tool, without the user's explicit go-ahead in this conversation. Never send the email; it's a draft for the user to send.

### Without a Notion connector

Give the action items as:
- a **markdown table** they can paste into a Notion page (Notion turns it into a simple table), and
- on request, a **CSV** with the header `Task,Owner,Due,Status,Meeting,Source quote` and dates as `YYYY-MM-DD`, which Notion can import into a new database (Import → CSV) or merge into an existing one.

## Tone

Plain and neutral. Use the participants' own words for the important parts. No judgments about how the meeting went or who was right. Use names as they appear in the notes; don't guess surnames or job titles.

## Self-check before handing over

- Every owner in the Action items table took or was given that task in the notes. Everything else is Unassigned.
- Every date is either stated or clearly implied, and converted correctly from the meeting date. Everything else is "No date given".
- Nothing in Decisions is really an idea or an open question.
- Numbers, prices, names and dates match the source exactly.
- Every `[check: …]` appears in "Things to confirm".
- Nothing was written to Notion or sent anywhere without a yes.
