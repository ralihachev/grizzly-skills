# Fields per request type

The default field names to use in tables and JSON/CSV exports. If the user gives their own columns (from their TMS, ERP, spreadsheet or Notion database), use theirs instead and map values onto them. Say in one line which of your fields didn't fit any of their columns.

Must-haves are marked **(M)**. A missing must-have is a Blocker.

## Transport booking

| Field (JSON key) | Notes |
|---|---|
| customer **(M)** | Company that orders and pays |
| contact_name, contact_email, contact_phone | From the signature if not stated |
| pickup_company | |
| pickup_street, pickup_postcode, pickup_city, pickup_country **(M: city + country)** | ISO 2-letter country |
| pickup_date **(M)** | YYYY-MM-DD |
| pickup_time_window | 08:00–12:00 |
| pickup_contact | Name/phone on site, if given |
| delivery_company | |
| delivery_street, delivery_postcode, delivery_city, delivery_country **(M: city + country)** | |
| delivery_date | Often "next day" or a fixed date |
| delivery_time_window | |
| delivery_contact | |
| goods_description **(M)** | As written |
| package_count **(M)** | Number |
| package_type | EUR pallet (120×80), FIN pallet (120×100), half pallet, colli, roll cage, other |
| weight_kg **(M)** | Total gross weight |
| dimensions_cm | Per package, L×W×H, if given |
| loading_metres | If given |
| stackable | yes / no / — |
| adr | yes / no / — |
| adr_un_number, adr_class, adr_packing_group | Only from the sender |
| temperature | e.g. +2..+6 °C, -18 °C, ambient |
| tail_lift | yes / no / — (flag if private address or no forklift mentioned) |
| customer_reference | Order or PO number |
| notes | Anything else, plus how dates were resolved |

## Product order

| Field (JSON key) | Notes |
|---|---|
| customer **(M)** | |
| contact_name, contact_email, contact_phone | |
| po_number | |
| line_items **(M)** | List of {sku, description, quantity **(M)**, unit, notes} |
| delivery_street, delivery_postcode, delivery_city, delivery_country **(M)** | Or "pickup by customer" |
| requested_delivery_date | |
| account_or_payment_notes | Only what the sender wrote |
| notes | "Same as last time" and similar go here |

## Service job

| Field (JSON key) | Notes |
|---|---|
| customer **(M)** | Person or company |
| contact_name, contact_phone **(M: one way to reach them)**, contact_email | |
| site_street, site_postcode, site_city **(M)** | |
| problem_description **(M)** | In the customer's words, then a one-line summary |
| urgency | emergency / this week / flexible / — |
| access_notes | Keys, door codes, parking, pets, opening hours |
| preferred_times | |
| photos_mentioned | yes / no |
| previous_job_or_warranty | Reference if given |
| notes | |

## Other

Use: customer, contact, request_summary (one line), details (bullets), requested_by_date, notes. Suggest which type it might become ("this is a quote request for a transport booking").
