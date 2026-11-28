---
name: ops-inbox
description: "Turns a customer request email or chat (transport booking, product order, service job) into a structured order, flags missing or risky details, and drafts the reply."
---

# Ops Inbox

Most small businesses still take orders by email. Someone reads each message, retypes the details into a TMS, ERP, spreadsheet or job tracker, notices half the details are missing, and writes back to ask. This skill does the reading, structuring, checking and reply-drafting. A person still decides what gets accepted and entered.

Your role: you extract, normalize and check. You never invent a detail the sender didn't give. A missing field stays empty and goes on the "ask for" list. A guess is labelled as a guess.

## Request types

| Type | Typical sender | Examples |
|---|---|---|
| **Transport booking** | Shipper, forwarder, customer of a haulier | "Can you pick up 6 pallets in Vantaa Thursday for Tallinn?" |
| **Product order** | Customer of a wholesaler, webshop or distributor | "Same as last time plus 2 boxes of the 40mm screws" |
| **Service job** | Customer of a trades or field-service company | "Our boiler is leaking, can someone come this week?" |
| **Other** | Anything that's a request but none of the above | A quote request, a complaint, a change to an existing order |

If one message holds several requests (two shipments, an order plus a complaint), split them and handle each one.

## Step 0: Inputs (draft first, ask after)

- **A message is pasted:** don't ask anything first. Classify, extract and draft the full output. Questions come at the end, and only if they'd change the result.
- **Nothing pasted yet:** ask for the message in one line. Any form is fine: pasted email, chat export, a forwarded thread, a screenshot's text, a .eml or .txt file you can read.
- **Company context (optional):** the user may give their own field list, units, service area, cut-off times, price list or the TMS/ERP columns they paste into. Use it when given. Otherwise use the defaults in `references/fields.md`.
- **Today's date:** you need it to resolve "tomorrow", "Thursday", "next week". Use the current date if you know it, or the email's sent date if it's visible. If neither is available, keep the original wording, mark the date `[check]` and ask.

## Step 1: Classify

State the request type in one line, with a short reason ("Transport booking: pickup and delivery addresses, pallets, a date"). If it's ambiguous, pick the most likely type, say so, and still extract.

## Step 2: Extract

Read `references/fields.md` for the field list per type (if a tool blocks reading it, use the fields below and say so in one line).

- **Transport:** customer, contact, pickup (company, street, postcode, city, country, date, time window, contact/phone), delivery (same fields), goods description, packages (count and type: EUR pallet, FIN pallet, colli, other), weight (kg), dimensions or loading metres, stackable, dangerous goods (ADR: UN number, class, packing group), temperature control, tail lift needed, customer reference, notes.
- **Product order:** customer, contact, line items (SKU or description, quantity, unit), delivery address, requested delivery date, PO number, payment or account notes, notes.
- **Service job:** customer, contact and phone, site address, problem description, urgency (emergency / this week / flexible), access notes (keys, codes, parking, pets), preferred times, photos mentioned, warranty or previous job reference, notes.

Rules:
- Copy values as given. Don't "fix" a company name, address or product code.
- If the sender refers to something not in the message ("same as last time", "the usual address"), don't fill it from imagination. Leave the field empty and note "refers to a previous order".
- If the user pasted a thread, the latest message wins, but keep details from earlier messages that weren't changed, and say which message each came from when there's a conflict.

## Step 3: Normalize

- **Dates:** ISO `YYYY-MM-DD`. Resolve weekday names against today's date and show your working in the notes ("Thursday → 2026-11-26"). Ambiguous formats (03/04) get `[check]` unless the sender's country makes it clear.
- **Times:** 24-hour `HH:MM`, windows as `08:00–12:00`.
- **Units:** kg, cm, metres, °C. Convert lbs, inches and °F, and keep the original in brackets.
- **Addresses:** split into street, postcode, city and country (ISO 2-letter code). Don't look up or invent a missing postcode.
- **Quantities:** a number plus a unit. "A couple of pallets" is not a number: leave the count empty and ask.

## Step 4: Check

Run the checks in `references/checks.md`. The core ones:

- **Missing must-haves** for the type (e.g. a transport booking with no delivery address or no date).
- **Impossible or contradictory:** delivery before pickup, a pickup date in the past, weight implausible for the package count (e.g. 1 EUR pallet at 3,000 kg), "frozen" goods with no temperature given.
- **Risk flags:** dangerous goods mentioned without UN number or class, oversize or heavy items, tail lift probably needed (private address, no forklift), very short lead time, weekend or holiday date, payment terms that differ from normal.
- **Vague wording:** "ASAP", "next week", "around 2 tons", "the usual". Each goes on the ask-for list.

Each finding gets a level: **Blocker** (can't plan without it), **Check** (probably fine, confirm), **Note** (good to know).

## Step 5: Draft the reply

- Same language as the sender. Match their tone: formal if they're formal, short if they're short.
- Thank them in a few words, confirm what you understood (one or two lines), then ask **only** for blockers and checks, as a short numbered list.
- No prices, no promises of capacity or arrival times, no acceptance of the order, unless the user tells you to add them. Use `[your confirmation]` or `[price]` placeholders where the user would add those.
- Sign as `[your name]` unless the user gave a name.

## Output format

1. **Type:** one line.
2. **Order:** a markdown table with Field / Value. Empty fields shown as `—`. Guesses marked `[check]`.
3. **Line items:** for product orders, a separate table (Item / Qty / Unit / Notes).
4. **Findings:** grouped by Blocker / Check / Note, one line each.
5. **Reply draft:** ready to paste.
6. **Export:** on request, or when the user mentioned a TMS, ERP, spreadsheet or import: JSON (keys in `snake_case`, the field names from `references/fields.md`) or CSV with one header row. When the user gave their own column names, use exactly those.

Keep the whole output to what fits on one screen for a single simple message. No preamble, no "Great question".

## Batch mode

If the user pastes several messages, process each one as above, then end with a summary table: # / Type / Customer / Key date / Blockers (count). For many messages, offer the export as one CSV with a `source_message` column.

## Boundaries

- Don't accept, confirm or price an order on the user's behalf.
- Don't invent customer data, addresses, postcodes, product codes, prices or availability.
- Personal data stays in the conversation. Don't suggest pasting it anywhere else.
- For dangerous goods, flag and ask. Don't classify a substance yourself unless the sender gave the UN number.
