# Edge cases

## "Someone should…"
- "Someone should check the insurance" with no taker → action item, Owner **Unassigned**, and a line in the follow-up email under "Needs an owner".
- "We should probably…" said once with no agreement → **Ideas raised**, not an action.
- "Let's…" followed by agreement ("Yes, let's do that") → a decision, and an action if there's a concrete next step.
- A person volunteering conditionally ("I can look at it if I have time") → action with that owner, and add `[check: confirmed?]`.

## Changed minds
Meetings often reverse an earlier point ("Actually, let's keep the old price"). Use the **final** position. If the reversal matters, add one line in Decisions: "Kept the old price ($29). Raising it was discussed and dropped."

## No speaker names
Auto-transcripts often say "Speaker 1", "Speaker 2". Don't guess who is who. Use the labels as owners ("Speaker 2") and add `[check: who is Speaker 2?]`. If the user tells you the mapping, apply it everywhere.

## Several meetings in one paste
If the input clearly contains more than one meeting (different dates, a break with a new attendee list), ask whether to treat them separately. If the user doesn't say, produce one section per meeting, each with its own action items, and a combined action list at the end only if they ask.

## Very long transcripts
Read all of it first. Keep the summary short regardless of length; the length goes into the action table. If the transcript was cut off (ends mid-sentence, no closing), say so at the top: "The transcript seems to stop before the end of the meeting."

## A recording summary from another tool
Auto-generated summaries (Zoom, Meet, Teams, note-taker apps) sometimes state owners and dates that weren't really agreed. Treat them as notes, not facts. Keep their owners and dates only if they're stated clearly, and mention that the source was an automatic summary.

## Other languages
Write the output in the language of the meeting unless the user asks otherwise. Keep quotes in the original language. If the user asks for English output from a non-English meeting, translate the summary, decisions and actions, but keep the source quotes in the original with a short translation in brackets.

## Dates and time zones
- Convert "Friday", "end of next week", "the 15th" using the meeting date. "End of next week" → the Friday of the following week; state the date you used.
- "EOD", "end of month", "Q1" → convert only with a known meeting date; otherwise quote them.
- If attendees were in different time zones and a deadline includes a time, keep the time zone as said. If none was said, don't add one.

## Sensitive content
Meetings can include salaries, health, performance issues or customer data. Keep them out of the follow-up email unless the user asks to include them, and mention that you left them out: "I left the salary discussion out of the email; add it if everyone on the list should see it." Never send anything anywhere; the user sends the email.

## The user's own rough notes
If the input is the user's own shorthand ("ask M re contract fri", "pricing ↑?"), expand it carefully and mark guesses: "Ask Maria about the contract by Friday [check: is M Maria?]". Don't turn question marks into decisions.

## Nothing was decided
That happens. Say it plainly in the summary ("No decisions were made; the group agreed to meet again on Thursday") and keep the open questions list as the main output.
