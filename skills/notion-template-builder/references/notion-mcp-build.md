# Building through Notion MCP

Use this when Notion tools are available in the conversation. Tool names below are those of Notion's hosted MCP server; they may carry a prefix in your tool list. Tool schemas change: **read each tool's description and parameters before the first call** and follow them over anything written here.

## Before building

1. **Read the docs the server provides.** If a resource such as `notion://docs/view-dsl-spec` (the view configuration syntax) or similar docs are available, read them before creating views. Don't guess the filter/sort/group syntax.
2. **Find the parent page.** Ask where to build. Use `notion-search` for the page name, show the match (title + URL), and confirm. If they say "anywhere", create one new top-level page named after the system only after they agree.
3. **Show the final plan and get a yes.** One compact message: databases with property counts, relations, views per database, the Start here page. Ask: "Build this under [page]?"

## Build order (each step depends on the one before)

1. **Start here page** with `notion-create-pages` under the parent. Title = system name. Leave the body for the end.
2. **Databases** with `notion-create-database`, as children of the Start here page. Include the title property and all plain properties (select, multi-select, status, date, number, checkbox, URL, email, person, text) in the create call where the tool allows it. Note the database / data source IDs from each result.
3. **Relations** with `notion-update-data-source` once both databases exist. Make them two-way (dual property) and give each side the name from the plan. Fetch both databases afterwards to confirm both sides appeared with the right names.
4. **Rollups and formulas** with `notion-update-data-source`, after the relations they use.
5. **Views** with `notion-create-view` (type: table, board, list, calendar, timeline, gallery, and others the tool lists), each with its filter, sort and grouping from the plan, using the view DSL. Rename or adjust the initial view that `notion-create-database` made with `notion-update-view` instead of leaving a stray "Default view".
6. **Sample rows** with `notion-create-pages` with the database as parent, properties set to the plan's sample values. Create the "one" side first (clients), then rows that relate to them (projects, then tasks), passing the related page URLs/IDs in relation properties.
7. **Start here body** with `notion-update-page`: the how-to note, then linked views of the databases if the tools support adding them to a page (check `notion-create-view` and the page-content format the server documents). If they don't, list the linked views to add by hand in the finishing touches.
8. **Verify** with `notion-fetch` on each database: every property, every select/status option, every view. Fix gaps, then report.

## Gotchas

- **Select, multi-select and status options:** when you update one of these properties with `notion-update-data-source`, send the **complete** option list you want to keep. Options you leave out are removed, and removing an option clears it from every row that used it. Never update an existing user database's options without listing all current ones (fetch first).
- **Properties and page layout are separate calls** in `notion-update-data-source`. Don't combine them.
- **Relation filters** in views take page URLs or IDs, not titles. Fetch the target page first.
- **Relative date filters** ("this week", "next 7 days"): use what the view DSL supports; if it has no relative option for what you planned, pick the nearest one and tell the user.
- **Don't claim what you didn't do.** Database templates, buttons, page icons and covers, synced blocks, automations and locking: only say they're done if a tool call created them and a fetch confirmed it. Otherwise they go in the finishing touches list. As of late 2026, creating database templates and buttons through the hosted MCP is not something to count on.
- **Errors mid-build:** stop, say what was created so far (with links) and what failed, and offer to continue from that point. Don't silently create a second copy of a database.
- **Rate and size:** create sample rows a few at a time; keep sample data to 3-5 rows per database.

## Report after building

```
Built under [Parent page](url):
- Start here: [link]
- Clients: 6 properties, 2 views · [link]
- Projects: 9 properties, 3 views · [link]
- Tasks: 6 properties, 2 views · [link]
Sample rows: 3 clients, 4 projects, 6 tasks (delete them when you add real data).
Couldn't do through the tools: [list] → see finishing touches.
```

Then the finishing touches list and the 3-row test.
