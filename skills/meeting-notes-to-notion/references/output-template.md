# Output template

Use this structure. Drop a section if it would be empty, except Action items (write "No action items were agreed." so the user knows you checked).

```markdown
## [Meeting title] · [Weekday DD Mon YYYY]
**Attendees:** [names as they appear in the notes]  [check: anyone missing?] only if unclear

### Summary
[3-5 sentences: what the meeting was for, what was settled, what's still open. No filler.]

### Decisions
1. **[What was decided]**: [who decided or who agreed]. [Optional short quote: "…"]
2. …

### Action items
| # | Task | Owner | Due | Source |
|---|---|---|---|---|
| 1 | [Verb first: Send the revised quote to Hallo Bakery] | [Name or Unassigned] | [Fri 11 Dec 2026, or No date given, or "next week" (no date)] | ["I'll get that over by Friday" (Maria, 14:20)] |

### Open questions
- [Question] ([who's expected to answer, if named])

### Ideas raised (not decided)
- [Only if there were notable suggestions nobody agreed to]

### Follow-up email
**To:** [attendees, or the person the user named]
**Subject:** [Meeting title]: decisions and next steps

Hi [names or "all"],

Thanks for today. A quick recap so we're all on the same page.

**Decided**
- …

**Next steps**
- [Owner]: [task], by [date]
- Needs an owner: [task]

**Still open**
- …

[Next meeting: date and time, only if one was set.]

[your name]

### Things to confirm
- [check: …] listed in the order they appear above
```

## Formatting rules

- **Dates:** write them as `Fri 11 Dec 2026` in the summary and table. In CSV, use `2026-12-11`. If the meeting date is unknown, keep relative dates as quoted, for example `"Friday" [check: meeting date]`.
- **Times:** keep the time zone if one was mentioned. Don't add one.
- **Owners:** first names as used in the meeting are fine. "Me" or "I" in the user's own notes means the user; write "You" in the table and use their name in the email if they've given it.
- **Task wording:** start with a verb, include the object ("Send the revised quote to Hallo Bakery", not "Quote"). Keep the speaker's specifics (amounts, names, versions).
- **Source column:** a short quote (under ~12 words) or a timestamp. It's there so people can check where an action came from. Skip it when the notes are your user's own bullets with no quotes.
- **Length:** the summary plus decisions should fit on one phone screen. Put detail in the table, not in prose.

## Notion-ready table and CSV

Markdown table to paste into a Notion page:

```markdown
| Task | Owner | Due | Status | Meeting |
|---|---|---|---|---|
| Send the revised quote to Hallo Bakery | Maria | 2026-12-11 | Not started | Weekly ops · 7 Dec 2026 |
```

CSV for Notion import (Import → CSV), with quotes around fields that contain commas:

```csv
Task,Owner,Due,Status,Meeting,Source quote
"Send the revised quote to Hallo Bakery",Maria,2026-12-11,Not started,"Weekly ops · 7 Dec 2026","I'll get that over by Friday"
"Find a second supplier for oat milk",,,"Not started","Weekly ops · 7 Dec 2026","someone should look at a backup supplier"
```

Empty Owner and Due stay empty. Don't fill them in.
