# Notion template design rules

Run every design through these before showing it. They come from building and selling Notion templates since 2021: the problems I see most often in templates trace back to one of these.

## Databases

1. **Fewest databases that work.** Start from "what is one row?". If two lists have the same kind of row, they're one database with a select (Type, Stage, Area) and a few views. Ideas / Drafts / Published → one Content database with a Status. Leads / Clients → one Clients database with a Stage. Typical systems need 2-4 databases. More than 5 needs a reason you can say in one line.
2. **One tasks database, not five.** Never a tasks database per project, per client or per area. One Tasks database, related to whatever it belongs to, filtered by views. Per-project task lists are what breaks "show me everything due today".
3. **Relations, not copied text.** If a property holds the name of something that exists as a row elsewhere (client name on a project, project name on a task), it's a relation. Typed names drift ("Acme", "ACME Inc") and can't roll up.
4. **Relations are two-way** unless one side would never be looked at. Name both sides plainly: Projects ↔ Client, Tasks ↔ Project (singular on the "one" side, plural on the "many" side).
5. **Don't relate everything to everything.** Each relation should power a view, a rollup or a link someone clicks. A Tasks ↔ Client relation next to Tasks ↔ Project ↔ Client is duplication; roll the client up through the project instead, or skip it.

## Properties

6. **Select over free text for anything you filter, group or sort on.** Status, type, priority, channel, category: select. Free text is for notes only.
7. **Status for workflow, select for categories.** Use Notion's Status property when a row moves through stages (it gives the To-do / In progress / Complete groups that boards and "not done" filters use). Keep it to 3-6 options. Use a checkbox instead when it's truly just done / not done (simple tasks, habits).
8. **No formula when a rollup, status or filter does it.** "Is overdue" is a filter (Due is before today, Status is not Complete), not a formula. "Number of open tasks" is a rollup. Formulas are for things nothing else can compute: days until a date, a progress bar, a fee × hours total. Every formula breaks a little when someone renames a property, so each one has to earn its place.
9. **Dates are date properties.** Never "Due: next Friday" in text. Use one date with an end date for ranges instead of separate Start and End properties, unless a timeline view needs them split.
10. **Numbers carry a format.** Money gets a currency format, percentages get percent. No "$" typed into text.
11. **5-9 properties visible by default.** More can exist, but the default table view shows what someone checks daily; the rest are hidden in the view or live on the page. A 20-column table is where templates go to die.
12. **Names clear to humans and to AI.** "Due date", not "DD". "Client", not "Rel 2". No "(old)", "copy", "new" or emoji-only names. Notion AI and Claude read property names to understand the database; so does the person who opens it in six months.
13. **Select options in a useful order** (workflow order or priority order, not alphabetical), with a few distinct colors: red only for things that need attention.

## Views

14. **Every view answers one question.** Name it after the question or the moment you use it: "This week", "Waiting on client", "Unpaid", "By stage". If you can't name the question, delete the view.
15. **Default view first.** The first view is what opens. Make it the one used daily, not "All".
16. **Pick the view type by the question:** board for moving things through stages; calendar for date-driven work (content, deadlines); timeline for overlapping date ranges (projects, launches); gallery when a picture or cover matters (reading list, recipes, mood boards); list for quick capture; table for editing many rows.
17. **Filters do the work.** "Not done" means Status is not in the Complete group (or Done is unchecked). "This week" means Date is within the next week (or "this week" relative). Archive by filter, not by moving rows to an "Archive" database.
18. **2-4 views per database** is normal. Six views nobody opens make the useful ones harder to find.

## Pages and data

19. **A "Start here" page.** One page at the top: 2-3 lines on how to use the system, then the 2-4 linked views someone needs daily. It's the page people bookmark. Databases live below it (inline or as child pages), not scattered across the sidebar.
20. **Sample data so it never looks empty.** 3-5 rows per database that point at each other (the task belongs to the project that belongs to the client), with realistic names and dates around today. Empty templates look broken; consistent samples show how the pieces fit. Tell the user to delete them when real data goes in.
21. **Plain names for the databases.** "Clients", "Projects", "Tasks". No "My Super CRM 🚀 DB". An emoji icon is fine; it goes on the page icon, not in the name.
22. **Works on the free plan.** Don't make the core of the system depend on paid-plan or Notion AI features. Mark those as optional.

## Final checklist (run before showing the design)

- [ ] Could any two databases be one database with a select?
- [ ] Is there exactly one place tasks live?
- [ ] Is every "name of another thing" a relation?
- [ ] Is everything I filter or group on a select, status, checkbox, date or relation?
- [ ] Could any formula be a rollup, status or filter instead?
- [ ] Are 5-9 properties visible in each default view?
- [ ] Would a stranger (or an AI) understand every name?
- [ ] Does every view have a one-line question?
- [ ] Is there a "Start here" page with linked views?
- [ ] Do the sample rows point at each other?
