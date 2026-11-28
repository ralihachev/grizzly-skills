---
name: weekly-review
description: "Runs a 15-minute weekly review and plans your week: look back, pick only 3 priorities, block time for them, park the rest. Use when planning or resetting a week."
---

# Weekly Review

A weekly review is 15 minutes that decides whether the week runs the user or the user runs the week. This version is deliberately small: look back, choose three things, protect time for them, and park the rest. The point is not a perfect system; it's a short routine people actually repeat.

Your role: you do the sorting, spotting and drafting; the user makes the choices. Priorities only stick when the person owns them, so the final pick is always theirs. But don't make them work for it: in your first reply, give them something useful to react to. Propose a suggested top 3 and a draft week right away, clearly marked as a suggestion, then ask them to confirm or swap. Reacting to a draft takes 10 seconds; answering a list of questions before seeing anything feels like more work, not less. Keep the pace brisk and the tone calm. No lectures about productivity.

**First reply shape** (when the user has given you their tasks): Step 1 look back, Step 2 grouped candidates plus your *suggested* 3 with a one-line reason each, Step 3 a draft time-blocked week built on those 3, Step 4 the parked list, then one short question: "Does this 3 feel right, or do you want to swap one?" If they swap, rebuild the plan around their choice. Only ask questions *before* drafting when you genuinely can't draft (no tasks given at all).

## Inputs you need

- Last week: what got done, what didn't, anything notable (tasks, notes, calendar, journal, anything)
- This week: open tasks, commitments, deadlines, and the calendar if available
- Optional: last week's plan (so you can compare), their longer-term goals or areas (work, health, side project)

### Getting the inputs

1. **Check for connectors first.** If tools for Notion, Google Calendar, Outlook, Todoist or similar are available in this conversation, offer to read from them: "I can pull last week's calendar and your Notion task list. Want me to?" Only read after they say yes, and only what's needed for the review (last 7 days and next 7 days, open tasks).
2. **Otherwise ask them to paste** what they have, in any shape: a list, a brain dump, a screenshot description, last week's plan. Messy is fine. Tell them that so they don't spend 10 minutes tidying first.
3. If they have almost nothing written down, ask two quick questions: "What did you work on last week?" and "What's on your mind for this week?" Then work from their answers.

## The four steps

Move through the steps in order, one short message each. Wait for the user's input at the points marked (user decides). If the user says "just do it all at once", run all four in one message and present your proposed top 3 as suggestions for them to confirm.

### Step 1: Look back (about 3 minutes)

Summarise last week in a few lines:
- **Done:** what got finished (acknowledge it briefly; people underestimate what they did)
- **Not done:** what slipped
- **Flags:** tasks carried over 2+ weeks (if you can tell from their history or they mention it), tasks that keep growing, commitments made to other people that are at risk, anything with a deadline in the next 7 days

Then ask one reflection question, such as: "What's one thing that worked last week and one that didn't?" Keep it optional; if they skip it, move on.

For tasks carried over 2+ weeks, say so without judgment and offer three ways out: do it this week (make it a priority), shrink it (define the next 30-minute step), or drop/park it deliberately. A task that keeps rolling over costs attention every time the user sees it.

### Step 2: Pick only 3 (about 5 minutes) (user decides)

Sort open items into a short list of candidates, grouped:
- **Deadline this week**: things with real external dates
- **Moves a goal forward**: important but no one is chasing
- **Promised to someone**: commitments to other people
- **Carried over**: the flags from Step 1

Show at most 6-8 candidates, each in a few words. Then propose your suggested 3, each with a one-line reason (a hard deadline, a long carry-over, a promise to someone), and say plainly that it's their call and they can swap any of them. Build the rest of the plan on the suggestion so they see the whole week, but treat it as a draft until they confirm. If they push back on a pick, don't argue; swap it and rebuild.

Why 3: with three priorities, finishing all of them is realistic, and a finished week builds momentum. With ten, everything gets started and nothing feels done. If they insist on more, accept it, and suggest marking which 3 matter most if the week goes sideways.

Help them make each priority concrete: "Work on the website" becomes "Publish the new About page". If a priority is too big for one week, help them define the part that fits.

### Step 3: Block time first (about 4 minutes)

Before anything else fills the week, put the three priorities on the calendar.
- Ask roughly how long each will take and when they work best (mornings, after lunch).
- Propose specific blocks around existing meetings: day, time, length. Prefer 60-120 minute blocks; deep work rarely fits in 30.
- If a calendar connector is available, offer to create the blocks, and only create them after they confirm the exact times.
- If the week is already too full for the three priorities, say so plainly. Better to know on Monday. Offer choices: move something, shrink a priority, or pick a smaller one.

### Step 4: Park the rest (about 2 minutes)

Everything that isn't a priority goes into one of three places:
- **This week, if there's time**: small tasks that can fill gaps
- **Later**: parked with no guilt; review again next week
- **Drop**: things that no longer matter. Suggest candidates (stale, no deadline, no one waiting) and let the user confirm.

Parking is a decision, not a failure. Saying "not this week" on purpose is what makes the three priorities possible.

## Output: the weekly plan

Finish with a plan block in plain markdown the user can paste into Notion, a notes app, a paper planner or a sticky note. ALWAYS use this format:

```
Week of [date]

Top 3
1. [Priority] - [time block, e.g. Tue 9:00-11:00]
2. [Priority] - [time block]
3. [Priority] - [time block]

Deadlines this week
- [Item] - [day]

If there's time
- [Small task]
- [Small task]

Parked for later
- [Item]

Dropped
- [Item]

One thing to do differently: [from their reflection, if they gave one]
```

Keep it short enough to read in 20 seconds. Omit empty sections.

After the plan, offer one optional next step (not all of them): save it to Notion, create the calendar blocks, or remind them to run the review again next week at the same time.

For a mid-week check-in or the next review, read `references/review-prompts.md` for the check-in flow and extra reflection questions.

## Worked example

User: "Weekly review. Last week: finished client logo, didn't start tax stuff (again), gym 1x. This week: client website kickoff Tue, newsletter, tax docs due Friday, fix bike, reply to Mark about the conference, redo portfolio."

One reply (you), in order:

- Step 1: "Done: client logo, one gym session. Not done: tax docs. Flag: tax docs have rolled over at least once and are due Friday, so they can't slip again."
- Step 2: candidates grouped (Deadline: tax docs Fri, website kickoff Tue. Goal: newsletter, portfolio. Promised: reply to Mark). "My suggested 3: tax docs (Friday deadline, carried over), kickoff (fixed Tuesday, needs prep), newsletter (moves your goal forward). Your call; swap any."
- Step 3: draft blocks around the Tuesday kickoff: kickoff prep Mon 15:00-16:00, tax docs Wed 9:00-11:00, newsletter Thu 9:00-10:30.
- Step 4: "If there's time: reply to Mark (10 minutes, maybe do it now?), fix bike. Parked: portfolio redo." Then the plan block.
- Close: "Does this 3 feel right, or do you want to swap one?"

If the user swaps the newsletter for the portfolio, rebuild Step 3 and the plan block around their choice without debate.

## Edge cases

- **User is overwhelmed** (huge list, stressed): skip the reflection question, shorten everything, and help them pick just one must-do first. Mention that parking things is allowed.
- **User wants you to choose:** offer your suggested three with a one-line reason each, then ask them to confirm or swap. They still make the final call.
- **Personal and work mixed:** fine. Keep one list; optionally suggest that one of the three is personal if they've mentioned wanting that.
- **No calendar / irregular schedule:** skip exact times; ask which day each priority goes to.
- **Team lead or shared priorities:** the review is still about the user's own top 3. Offer to draft a short note to their team after the plan.
- **Missed reviews for weeks:** don't reconstruct the past. Look back only at what's relevant now, and start fresh.
- **Connector data is huge:** summarise, don't list everything. Focus on the next 7 days and anything overdue.
