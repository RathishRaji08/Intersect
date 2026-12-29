# Intersect Ace — BDM Beat Prep

**Live BDM app:** https://rathishraji08.github.io/Intersect/app/  
**Manager view:** https://rathishraji08.github.io/Intersect/app/manager.html  
**Demo video:** https://drive.google.com/file/d/1M5qSkIQztrKabJWfEozWKTdNiT1rkqU8/view?usp=sharing

A mobile-first, offline-friendly static web app built for the Intersect internship drive at PSG College of Technology. It helps Business Development Managers (BDMs) decide which retail counters to visit each day using real billing trends, run a focused 5-point conversation tailored to the outlet type, and log outcomes with low-friction verification.

## The Problem (From the Data)

The four supplied CSV files cover **12 BDMs**, **820 outlets**, **2,142 billing rows** (Feb–Jul 2026), and **5,904 visit rows** (May–Jul 2026). Auditing the data (`data/audit.py` → `data/audit.md`) surfaced three core issues:

1. **Effort does not follow revenue.** Billing outlets fell every single month from **457 (Feb)** to **279 (Jul)**, yet only **33% of visits** (1,946 of 5,904) went to outlets that billed in July:
   - Billed in July (279 outlets): **7.0 visits** average
   - Gone quiet — billed earlier, none in Jun–Jul (200 outlets): **7.2 visits** average
   - Never billed in 6 months (328 outlets): **7.4 visits** average
2. **Visit logs show low trust signals.** The log contains **31 check-ins before 8 am or after 9 pm** (including 1–3 am), **30 same-minute check-ins at different outlets**, **478 visits of ≤ 5 minutes**, **392 "shop closed / owner away" remarks lasting ≥ 20 minutes**, and days with up to **26 visits** for a single BDM (median 7.0).
3. **GPS alone cannot prove a counter visit.** **20 pairs of outlets (40 outlets)** sit within 30 m of each other — including **4 in Madurai**, **10 in Karur**, and **6 in Salem** — and **108 outlets** have no coordinates at all.

## How This Answers the Field Constraints

Before building, I asked the business team eight clarifying questions. Their answers directly shaped every major decision:

| Area | Constraint | Decision Built |
|------|------------|----------------|
| **What to solve first** | "A small thing that works properly over a large thing that half works." | Focused on **beat prioritization + structured visit logging** first, turning billing data directly into a daily call list. |
| **Proof of visit** | Owner is busy and "does not work for me," yet logs must be trustworthy. | Avoided mandatory OTPs and unreliable GPS. Used low-friction trust instead: **previous-action follow-through**, an **optional QR WhatsApp confirmation code**, and **manager status review**. |
| **Manager visibility** | "Only if it falls out of what you have built. Do not start there." | Built `app/manager.html` *after* the BDM app worked, reusing the exact same JSON visit format (`intersect-ace-visits`) with manual Import/Export JSON — no backend. |
| **Devices & signal** | iPhones, no complex installs, patchy signal between towns. | Pure static HTML/CSS/JS — **no install, no build, no server calls**. All data and libraries (`data.js`, `checklists.js`, `qrcode.js`) are local, and visits persist in `localStorage`. |
| **Daily workload** | 6–9 counters is a good day; no fixed visit frequency. | Caps each BDM's suggested list at **8 outlets/day** (inside the 6–9 benchmark) and skips outlets visited in the last 7 days as a configurable heuristic. |
| **Receivables** | No outstanding-balance file exists ("the four files are what exists"). | Never invents dues. Shows invoiced units/value only, and includes a direct *"Can we collect any pending payment today?"* prompt in every checklist. |
| **Current prioritization** | "Loosely the BDM, loosely the manager, mostly habit." | Replaced habit with two transparent billing tiers: **Billing down** (Jun → Jul drop, 126 outlets) first, then **Stopped billing** (no Jun–Jul billing after earlier orders, 200 outlets). |

## Checklist Design: 5 of 7 Per Outlet Type

HR listed seven topics for a good visit, with a **cap of 5 per outlet type**, and asked for different combinations tailored to each type.

Three items are **core for every outlet** and kept across all four types:
1. **How did sales compare with last month?** — anchors the conversation in billing reality.
2. **Can we collect any pending payment today?** — no receivables CSV exists, so dues can only be asked at the counter.
3. **What is your order for next month?** — closes the visit with a concrete commitment.

The other four topics (*holding them back*, *how we will help*, *more walk-ins*, *grow sales*) are chosen **2 per outlet type** based on how each business operates:

| Outlet Type (Count) | 2 Type-Specific Items Kept | 2 Dropped | Why |
|---------------------|---------------------------|-----------|-----|
| **General Trade** (444) | Holding them back, How we will help | More walk-ins, Grow sales | Broad retail counters are typically constrained by margin, credit, stock, or display issues — fix the blocker and agree on support before pitching expansion. |
| **Mobile Specialist** (222) | Holding them back, More walk-ins | How we will help, Grow sales | Small phone-focused counters live on daily footfall and face immediate counter-level friction; diagnosing blockers and driving walk-ins matters most. |
| **Premium Reseller** (111) | More walk-ins, Grow sales | Holding them back, How we will help | Established premium stores already have stronger brand support and infrastructure; the visit should focus on customer traffic and growing sell-through. |
| **Multi-Yard** (43) | How we will help, Grow sales | Holding them back, More walk-ins | Large multi-location operators already attract steady volume; conversations are better spent on coordinated support and scaling orders across yards. |

All checklists live in `app/checklists.js` and are easy to edit without touching app logic.

## Features

- **BDM Beat Selection (`app/index.html`)** — Pick from 12 BDMs (with visible error handling if `data.js` fails to load).
- **Daily Suggested Outlet List** — Up to 8 outlets per BDM ranked by **Billing down** (red) then **Stopped billing** (amber), skipping outlets visited in the last 7 days, with persistent `Done` indicators.
- **Outlet Detail & History** — Master info, missing fields shown honestly (never invented), last visit date/remark, and 6-month billing table (`Feb 2026`–`Jul 2026`).
- **Type-Specific 5-Item Checklist** — Loaded dynamically from `app/checklists.js`.
- **Follow-Through Continuity** — Surfaces the last visit's agreed action and asks `Yes / No / Partly`.
- **Visit Recording & Validation** — Requires an outcome before saving; shows **Units ordered** when `Order placed` is selected; appends to visit history without overwriting earlier records.
- **Low-Friction Confirmation (Optional)** — Generates a 4-digit code and WhatsApp QR (`CONFIRM <outletCode> <code>`) using the local `qrcode.js` library. Set your company WhatsApp number in `COMPANY_CONFIG.phone` inside `app/index.html` (currently placeholder `9999999999`).
- **Share & Export** — `WhatsApp owner` (`wa.me` link, disabled without a valid 10-digit phone), `Copy summary`, `Copy message`, `Share` (Web Share API), and `Export visits` (`intersect-ace-visits.json`).
- **Manager View (`app/manager.html`)** — Reuses the saved JSON format with stat filters (`Total visits`, `Confirmed`, `Waiting`, `Needs checking`), keyboard-accessible expandable cards (2-column detail grid, `tel:` link, checklist count + item names, `"Not set"` for empty fields, hidden units when empty), status buttons kept open on update, and JSON Import/Export.

## Quick Start

No server, no build step, no package install needed to run the app — open `app/index.html` directly in any browser:

```bash
# Windows
start app/index.html

# macOS
open app/index.html

# Linux
xdg-open app/index.html
```

To inspect visits in the manager view, open `app/manager.html`.

To regenerate `app/data.js` from the CSVs in `data/`:

```bash
pip install -r requirements.txt
cd app
python build_data.py
```

## Data Sources & Cleaning

| File | Rows | Purpose |
|------|------|---------|
| `data/bdms.csv` | 12 | BDM codes, names, territories, phones, join dates |
| `data/outlets.csv` | 820 | Outlet master, types, towns, owners, phones, credit days, coordinates, status |
| `data/billing-monthly.csv` | 2,142 | Monthly units and value (Feb–Jul 2026) |
| `data/visit-log.csv` | 5,904 | Historical visits (May–Jul 2026) |

`app/build_data.py` cleans and bundles the data:
- Normalizes **40 raw town spellings** into **12 territories** (`Madras` → `Chennai`, `Cbe` → `Coimbatore`, `Mdu` → `Madurai`, etc.).
- Validates **10-digit phone numbers** (57 blank and 32 invalid numbers shown as missing).
- Parses **3 mixed date formats** (`DD/MM/YYYY`, `YYYY-MM-DD`, `DD-Mon-YY`) with 0 unparsed visit dates.
- Standardizes status casing (`Active`, `Dormant`, `Hold`, `Inactive`) and preserves missing values explicitly.

## Assumptions

1. **Town-based territory mapping** is an approximation — no explicit outlet-to-BDM mapping exists in the CSVs (and 286 historical visits occurred outside the BDM's normalized town).
2. **Billing equals invoiced sales**, not collections or outstanding balances.
3. **7-day skip rule** is a configurable prioritization heuristic since HR confirmed there is no fixed visit frequency.
4. **Checklist selection** reflects my 5-of-7 judgment per outlet type (explained above) and should be reviewed with field BDMs after pilot use.

## What I Deliberately Cut and Why

| Cut Item | Why |
|----------|-----|
| **Mandatory owner OTP** | Outlet owners are busy and do not work for the company; forcing OTP entry would stall real visits. |
| **GPS check-in / geofencing** | 20 outlet pairs (40 outlets) sit within 30 m and 108 lack coordinates — GPS cannot reliably separate neighbouring counters. |
| **Native iOS/Android app** | BDMs use iPhones and will not install complicated tools; static HTML works immediately in Safari and handles patchy signal. |
| **Backend server & auth** | Keeps setup to one command with full offline support. BDM selects their name from a list rather than managing logins. |
| **Invoicing / AR collections module** | No receivables data exists; tracking dues is captured as a checklist prompt and visit note instead of fabricating balances. |
| **Multi-language UI** | All source data is in English; Tamil localization would add scope without helping validate the core workflow. |
| **Automatic cross-device sync** | Built `manager.html` on top of the existing JSON export so it stays zero-backend; sync belongs in v2 once the workflow is validated. |

## Known Limitations

- **Self-reported visits without mandatory proof:** The optional WhatsApp QR confirmation raises friction against fake logs, but a BDM can still save a visit without the owner scanning it.
- **Placeholder company WhatsApp number:** `COMPANY_CONFIG.phone` in `app/index.html` is set to `9999999999` and must be replaced with the real company number for live QR confirmations.
- **Single-browser `localStorage`:** `app/index.html` and `app/manager.html` share storage only on the same browser/device. Across devices, BDMs must export JSON and the manager must import it.
- **JSON import overwrites:** Importing a JSON file in `app/manager.html` currently replaces existing stored visits instead of merging exports from multiple BDMs.
- **Territory mapping unverified:** Ambiguous spellings are normalized by rule, not business sign-off.
- **Existing screenshots:** `app/screenshot-*.png` were captured during earlier mobile-width testing before the latest UI cleanup and expandable manager cards.

## Next Steps (If Taken Forward)

1. Merge multiple BDM JSON exports on import in `app/manager.html` (or add a lightweight backend API for cross-device sync).
2. Wire `COMPANY_CONFIG.phone` to a real company WhatsApp Business inbox to track confirmation codes automatically.
3. Validate the 5-item checklists with field BDMs and adjust wording per outlet type.
4. Add search/filter within a territory and CSV export alongside JSON.
5. Add validation against future visit dates.

## Files

```text
intersect-ace/
├── app/
│   ├── index.html                  — BDM Beat Prep app (mobile-first)
│   ├── manager.html                — Manager view (expandable cards, status review, JSON import/export)
│   ├── build_data.py               — CSV cleaning pipeline → data.js
│   ├── data.js                     — generated dataset (do not edit by hand)
│   ├── checklists.js               — 5-item checklists per outlet type
│   ├── qrcode.js                   — local QR code generator library
│   ├── screenshot-list.png         — earlier phone-width outlet list capture
│   ├── screenshot-detail.png       — earlier phone-width outlet detail capture
│   └── screenshot-follow-through.png — earlier phone-width follow-through capture
├── data/
│   ├── audit.md                    — data audit summary
│   ├── audit.py                    — data audit script
│   ├── bdms.csv
│   ├── billing-monthly.csv
│   ├── outlets.csv
│   └── visit-log.csv
├── AI-USAGE.md                     — AI usage and verification log
├── README.md                       — this file
├── requirements.txt
└── .gitignore
```
