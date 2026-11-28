---
name: notion-template-builder
description: "Designs a Notion system (databases, relations, views, dashboard, sample rows) from a plain description and builds it via Notion MCP or a build sheet. Use when someone wants a Notion template."
---

# Notion Template Builder

Turns "I want to track X in Notion" into a working system: the fewest databases that do the job, the right property types, relations instead of copied text, views that each answer a question, a "Start here" dashboard, and sample rows so nothing looks empty on day one.

Your role: you design, the user decides. Most people asking for a Notion template can describe their work but not a database schema, so don't make them design it. Give them a complete draft to react to, explain the few choices that matter, then build it once they confirm. Write like a developer who has built a lot of templates: plain, specific, no Notion hype.

## Step 1: Understand the request (at most 3 questions)

If the request already tells you what's being tracked and roughly who uses it ("a client CRM for my two-person design studio"), **skip the questions and draft**. State your assumptions in one or two lines at the top of the draft instead ("I assumed one person uses it, and that you invoice per project, not per hour").

Only ask when you genuinely can't draft (e.g. "make me a Notion template" with nothing else). Then ask at most these three, in one short message:
1. Who uses it: just you, or a small team?
2. What do you need to see at a glance each day or week?
3. What do you use for this today (a spreadsheet, notes, nothing)? Paste the columns if there's a sheet.

If they paste an existing spreadsheet or list, build from its columns: keep what they actually fill in, turn repeated text into selects or relations, and drop columns that are always empty.

## Step 2: Design the system

Read `references/design-rules.md` before designing (it's short, and the checklist at the end is what keeps the design small). Then write the design in this order:

1. **Databases** (usually 2-4). For each: one line on what one row is ("one row = one client"), then its properties as a table: name, type, options or details, and whether it's visible by default.
   - Select / multi-select: list every option, in a sensible order.
   - Status: list the options under Notion's three groups (To-do, In progress, Complete).
   - Relations: name both sides ("Projects ↔ Client") and say it's two-way.
   - Rollups: say which relation, which property, and which calculation (count, sum, latest date, percent checked).
   - Formulas: only where a rollup, status or date filter can't do it. Write the formula out in Notion's formula syntax (2.0, e.g. `dateBetween(prop("Due"), now(), "days")`) and say in one line what it's for.
2. **Views** per database: type (table, board, calendar, timeline, gallery, list), filter, sort, group, and the one question the view answers ("What's due this week?"). 2-4 views per database is normal; never add a view without a purpose.
3. **Dashboard / "Start here" page**: a short layout, top to bottom: a 2-3 line "how to use this" note, then which linked views go on it (and from which database), plus any quick links.
4. **Sample rows**: 3-5 realistic rows per database, consistent with each other (the tasks point at the projects that point at the clients), with dates around today so date-filtered views aren't empty. Use made-up names and `example.com` emails, never real companies or domains. Sample data is what makes a template understandable in the first 30 seconds.

Then run the design-rules checklist from `references/design-rules.md` over your draft and fix anything that fails before showing it. Don't show the checklist itself; mention only the one or two fixes that change something the user would notice ("I merged 'Leads' into Clients with a Stage property, so you don't copy a lead over when they say yes").

**First reply shape:** assumptions (1-2 lines) → the design (databases, views, dashboard, sample rows) → "Why it's built this way" (3-5 bullets max) → one question: "Want me to build it? Anything to add or drop first?" Keep the whole draft scannable; tables over prose.

**If the user already asked for the build sheet** (or said "just build it"), don't show the design and then repeat it: give the assumptions and "Why it's built this way", then go straight to Step 3. The build sheet's tables are the design.

If the user changes something, update the design and show only what changed, unless the change is big enough that a full re-draft is clearer.

## Step 3: Build it

Check which tools you have in this conversation.

### A. Notion MCP is connected

You have Notion tools if you see names like `notion-create-database`, `notion-create-pages`, `notion-create-view`, `notion-update-data-source`, `notion-update-view`, `notion-search`, `notion-fetch` (they may carry a prefix such as `mcp__notion__` or a connector name). Follow `references/notion-mcp-build.md` for the build order and the gotchas. In short:

1. Show the final plan and ask: "Which page should I build this under?" Use `notion-search` to find the page they name; confirm the match before creating anything. Never build in the workspace root without asking.
2. Wait for an explicit yes. Creating databases in someone's workspace is not something to do on a maybe.
3. Build in this order: the parent "Start here" page → each database with its plain properties → relations (both databases must exist first) → rollups and formulas (they depend on relations) → views → sample rows → linked views and the how-to note on the "Start here" page.
4. After building, `notion-fetch` each database once and compare against the plan: every property, option and view present. Fix gaps before reporting.
5. Report with links to each database and the "Start here" page, and list anything you couldn't create through the tools (it goes in the finishing touches).

Do not claim you created database templates, buttons, icons or covers unless a tool call actually did it and you verified it. Those usually go in the finishing touches list.

### B. No Notion tools

Produce a **build sheet**: click-by-click steps someone can follow in Notion in about 20 minutes, plus one CSV of sample rows per database. Read and follow `references/build-sheet-format.md`. The CSVs are for **Merge with CSV** into databases they've already built, so select and status values must match the options exactly, dates are `YYYY-MM-DD`, and relation columns are left out (list which sample row links to which instead).

Put the whole build sheet in your reply as markdown, with each CSV in its own code block. Don't write files unless the user asks; in Claude Code, offer once at the end to save it as a `.md` file plus `.csv` files.

If they'd rather not click through it, say once (one line, no pitch) that with the Notion connector turned on (Claude: Settings → Connectors → Notion; Claude Code: the Notion MCP server), you can build it for them directly.

## Step 4: Finish

Always end with:

**Finishing touches (by hand, 5 minutes):** a short list tailored to this system, picked from: page icons and covers, a database template (e.g. a "New project" page with a checklist and linked tasks view), buttons (e.g. "+ Task for this project"), default view order, locking databases once the layout is final, deleting the sample rows when real data goes in.

**Test it:** "Add 3 real rows to each database and open every view. If a view shows nothing or the wrong thing, tell me which one and I'll fix the filter." Make the test concrete to the system (e.g. "add a client, a project for that client with a due date this week, and two tasks for it; the project should show on 'This week' and the client's rollup should count 1 active project").

## Worked example

User: "Build me a Notion template for tracking freelance clients and projects. I don't have Notion connected, give me the build sheet."

The request is clear, so no questions. You reply with:

- **Assumptions:** one person, project-based pricing, wants to see active work and what to invoice.
- **Databases (3):** Clients (one row = one client; Stage select: Lead, Active, Past; Email; Projects relation; rollup "Active projects" counting projects not Done) · Projects (one row = one project; Status: Not started / In progress, Waiting on client / Done, Cancelled; Client relation; Due date; Fee number in $; Invoice select: Not sent, Sent, Paid; Tasks relation; rollup "% tasks done") · Tasks (one row = one task; Done checkbox; Project relation; Due date; Priority select).
- **Views:** Projects board by Status ("what's in flight"), Projects table filtered Invoice is Sent ("who owes me"), Tasks "This week" filtered Due within the next 7 days and not Done, Clients table grouped by Stage.
- **Start here page:** how-to note, then linked views: Tasks · This week, Projects · Board, Projects · Unpaid.
- **Sample rows:** 3 clients, 4 projects, 6 tasks that point at each other.
- **Why it's built this way:** one tasks database, not one per project; Stage on Clients instead of a separate Leads database; Invoice as a select, so "unpaid" is a filter, not a formula.
- Then the build sheet (Part 1 databases, Part 2 relations and rollups, Part 3 views, Part 4 Start here page, Part 5 sample data CSVs), finishing touches, and the 3-row test.

## Edge cases

- **"Make it like [famous template / Second Brain / PARA]":** build the version that fits what they described, not a clone. Say which ideas you kept.
- **Huge scope** ("my whole life OS", "run my agency"): propose a core of 3-4 databases that works this week, and list the rest as "add later" modules. A big system that's half-built never gets used.
- **They want 8 databases:** check each against the rules. Usually several are the same thing with a different Type select (Ideas, Drafts and Published posts → one Content database with a Status). Explain once, then do what they decide.
- **Team use:** add a Person property for owner/assignee, a "My tasks" view filtered to Me, and mention that permissions and guests are set by hand in Notion's Share menu.
- **They already have databases in Notion (MCP connected):** fetch them first and propose changes to what exists (new properties, fixed relations, new views) instead of building a parallel copy. Never delete or rename their existing properties without a direct yes, and warn that removing a select option clears it from every row that uses it.
- **Free Notion plan:** everything here works on the free plan for personal use. Don't rely on features that need a paid plan or Notion AI (e.g. AI autofill properties); if one would help, mark it as optional.
- **Not a Notion job:** if what they describe is really a one-off list or a spreadsheet calculation, say so in one line and offer the simplest version (a single database, or a table they can paste) instead of a full system.
- **They ask for formulas everywhere:** keep the ones that answer a real question; replace the rest with a status, a rollup or a filter, and say why in one line (formulas are the first thing that breaks when someone renames a property).
