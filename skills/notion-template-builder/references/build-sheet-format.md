# Build sheet format (no Notion tools)

The build sheet is what the user follows in Notion by hand. Aim for about 20 minutes of clicking for a 3-database system. Write it so someone who has never made a relation can follow it. Use exactly these parts, in this order. Use the user's language for names if they wrote in another language.

## Part 1: Create the pages and databases

Start with:

1. Create a new page called **[System name]** (this becomes the "Start here" page). Add an icon if you like.
2. Inside it, type `/database` and choose **Database - Inline** (or full page). Name it **[Database 1]**.

Then, per database, a property table. Rename the default "Name" property to the title property name first.

```
### Database: Projects  (one row = one project)

| Property | Type | Options / details | Show in default view |
|---|---|---|---|
| Project | Title | (rename "Name") | yes |
| Status | Status | To-do: Not started · In progress: In progress, Waiting on client · Complete: Done, Cancelled | yes |
| Due | Date | | yes |
| Fee | Number | Format: US dollar | yes |
```

Under the table, only the click paths that aren't obvious, e.g.:
- Status: Notion adds "Not started / In progress / Done" by default. Click the property → Edit property → rename and add options under each group.
- Number format: click the property → Edit property → Number format.

Leave relation, rollup and formula properties out of Part 1; they're added in Part 2 once every database exists.

## Part 2: Relations, rollups and formulas

Per relation:

```
Relation: Projects ↔ Clients
1. In Projects, add a property → Relation → choose Clients.
2. Turn on "Show on Clients" (two-way). Name it "Client" on Projects and "Projects" on Clients.
```

Per rollup: database, property name, "Relation: X → Property: Y → Calculate: Z".

Per formula: database, property name, the formula in a code block (Notion formula 2.0 syntax), and one line on what it shows. Check the formula references property names exactly as written in Part 1.

## Part 3: Views

Per database, a table:

```
| View name | Type | Filter | Sort | Group / layout | Answers |
|---|---|---|---|---|---|
| Board | Board | Status is not Cancelled | Due ascending | Group by Status | What's in flight? |
```

Then one line: which view to drag to the first position (it opens by default), and which properties to hide in each view (to keep 5-9 visible).

Write filters the way Notion's filter menu reads: "Due is within Next week", "Status is not Done", "Done is unchecked", "Invoice is Sent". For relative dates use the options Notion offers (Today, This week, Next week, Past week, Next month, etc.).

## Part 4: The "Start here" page

Top to bottom, what goes on the page:
1. A 2-3 line note on how to use the system (write the actual text).
2. Linked views: "type `/linked` → choose **Linked view of data source** → pick [Database] → choose the [View name] view" (or create the same filter there). List each one.
3. Where the full databases go (below, or toggled under a "Databases" heading).

## Part 5: Sample data (CSV)

One CSV code block per database, 3-5 rows, consistent across databases.

Rules:
- Header row = property names exactly as in Part 1.
- Select / status values must match the options exactly (spelling and case).
- Dates as `YYYY-MM-DD`, around today's date so "This week" views show something.
- Checkboxes as `Yes` / `No`.
- Numbers without currency symbols.
- Made-up names, `example.com` emails, no real companies.
- After the link list, say what the rollups and views should show once linked ("Client X: Owes me = $650"), and double-check those numbers against the rows.
- **Leave relation, rollup and formula columns out.** After the import, link the sample rows by hand (list exactly which row links to which: "Website redesign → Client: Northwind Studio"). That list usually takes 2 minutes to click through.

How to import (say this once):
1. Save each block as a `.csv` file (e.g. `projects.csv`).
2. In Notion, open the database → `•••` menu (top right of the database) → **Merge with CSV** → pick the file. Rows are added to the database you built, with your property types kept. If you don't see Merge with CSV, use **Import → CSV** from the sidebar instead; that creates a new database, so then set the property types by hand.
3. If a select value comes in as a new option, the spelling didn't match; fix it in the property options.

## Close

End with the finishing touches list and the concrete 3-row test from SKILL.md. Keep the whole sheet in markdown with headings, so it pastes cleanly into a Notion page.
