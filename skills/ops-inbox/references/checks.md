# Checks

Levels:
- **Blocker:** you can't plan or enter the order without it.
- **Check:** probably fine, but confirm.
- **Note:** good to know, no action needed.

## All types
- Any must-have from `fields.md` missing → **Blocker**.
- Date in the past, or before today when the email was sent → **Blocker**.
- Vague date ("ASAP", "next week", "early December") → **Check**, and show the range you assumed.
- Refers to earlier context you don't have ("same as last time", "usual address", "as discussed") → **Check**, and list exactly what's missing.
- Two different values for the same field in a thread → **Check**, and show both with where they came from.
- Weekend or public holiday date (if you know the country's holidays) → **Note**.
- Sender's email domain or signature company differs from the customer named → **Note**. It may be a forwarder or agent.

## Transport booking
- Delivery date/time before pickup → **Blocker**.
- Weight per pallet above 1,000 kg (EUR/FIN) or the total clearly over a normal truck payload (~24,000 kg) → **Check**.
- Package count given but no package type → **Check**.
- "Frozen", "chilled", "fresh", "pharma" mentioned, but no temperature range → **Blocker**.
- Dangerous goods words ("ADR", "flammable", "batteries", "aerosols", "chemicals", "UN") without UN number and class → **Blocker**.
- Private home address, "no forklift", "street level", or heavy single items → tail lift **Check**.
- Pickup same day or next morning for a request sent in the afternoon → short lead time **Check**.
- Cross-border (different pickup and delivery countries) and goods that may need customs (outside the EU, or excise goods like alcohol and tobacco) → **Check** for documents.
- Long or oversize items (over 2.4 m, or dimensions above a standard pallet footprint) → **Check**.

## Product order
- Line item with no quantity, or a quantity without a unit where units vary (box vs piece) → **Blocker** or **Check**.
- Product described but no SKU, when the user said they use SKUs → **Check**.
- Unusually large quantity compared with the rest of the order (10× or more) → **Check** for a typo.
- Requested delivery date sooner than the user's stated lead time → **Check**.
- Payment terms or discount mentioned that the user didn't set as normal → **Check**.

## Service job
- No phone number and no email → **Blocker**.
- Safety words ("gas smell", "smoke", "sparks", "flooding", "no heating" in winter, "carbon monoxide") → mark the job **urgent** and add a **Note** reminding the user to follow their emergency procedure. Don't give the customer safety instructions beyond "if you smell gas or see sparks, leave and call the emergency number". The user decides on anything more.
- Access unclear for a business site after hours, or a tenant reporting a problem in a rented property → **Check** who authorizes the work.
- Mentions photos but none attached → **Check**: ask them to send the photos.
