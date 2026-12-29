# AI Usage Documentation

## AI Tools Used

- **OpenCode**: Initial code generation, implementation, CSV data cleaning pipeline, browser testing with agent-browser, README and documentation.
- **agent-browser (vercel-labs)**: Browser automation for testing the app at phone width (375px), verifying all three screens, testing save/persistence, and confirming edge cases.
- **Antigravity**: Debugging and fixing JavaScript/HTML issues in `app/index.html`, redesigning expandable saved-visit cards in `app/manager.html`, removing internal draft/disclaimer UI copy, running syntax and logic checks, and updating documentation.
- **Nemotron 3.5 Super VL Free**: a model I used inside OpenCode.



## How AI Was Used

1. **Analysing the business requirements** — Read the HR task description and understood the BDM-first workflow: counter-to-counter visits, 5-item checklist per outlet type, visit logging, and the need to prioritize outlets by billing behavior.

2. **Planning the BDM-first workflow** — Designed the "Beat Prep & Next-Action Card" flow: choose BDM → see 8 suggested outlets ranked by billing decline → open outlet for billing history, checklist, outcome, and agreed action → save visit with localStorage persistence.

3. **Cleaning and processing CSV data** — Wrote `build_data.py` to normalize 40 town spellings into 12 territories, clean phone numbers (10-digit format), parse mixed date formats (DD/MM/YYYY, DD-Mon-YY, YYYY-MM-DD), standardize status values, handle missing coordinates, and compute tier rankings (billing down vs stopped billing).

4. **Designing outlet prioritization** — Implemented tier ranking: outlets whose units fell from June to July (sorted by decline size), then outlets with no billing in June/July that billed earlier (sorted by most recent billed month, then total units). Skips outlets visited in the last 7 days of the log.

5. **Implementing the visit-recording flow** — Built `index.html` with three screens: BDM selection, outlet list with Done indicators, and outlet detail with billing table, draft checklist, outcome validation, and save/copy/share.

6. **Debugging and testing the interface** — Used agent-browser at 375px phone width to verify all three screens, test save/persistence across browser refresh, verify outcome validation prevents saving, and confirm "Done" indicators persist.

7. **Preparing project documentation** — Wrote README.md with assumptions, omissions, and next steps.

8. **Fixing bugs, redesigning manager cards, and preparing for push** — Fixed a syntax error in `app/index.html` (`saveVisit()`'s `bdmName` ternary missing `: ''`) that prevented the BDM list from rendering, added a visible error fallback in `renderBdmScreen()`, moved `isSaving = true` after outcome validation, added `id="units-ordered-row"` and removed the duplicate `outcome` `change` listener, added the missing closing `</div>` for `#screen-detail`, and removed the duplicate `generateConfirmCode()` declaration. Redesigned `app/manager.html` visit cards into keyboard-accessible expandable cards with a 2-column detail grid, checklist item names from `checklists.js`, `tel:` links, status badges, HTML escaping, and preserved open state across status changes. Removed internal draft/disclaimer copy (`DRAFT` badges, HR draft note, manual-sync warning banner, and WhatsApp note) from the UI and updated `README.md` and `AI-USAGE.md`.

## Specific AI Mistakes Caught

1. **Incomplete `outlets.csv` comparison (initial audit):** The initial audit script reported that outlet codes OA0509 through OA0761 (referenced in visit-log.csv and billing-monthly.csv) were missing from outlets.csv. I ran a full comparison script across all three files and found **zero missing codes** — all outlet codes in visits and billing exist in the outlet master.

   The mistake: the initial read of outlets.csv was truncated (the file has 820 rows, but only ~476 were visible in the first read), so the comparison was incomplete. I identified this limitation by re-reading the complete file and running a full set-difference check, confirming all 820 outlets are present and all visit/billing codes match.

   I avoided treating this incomplete data as confirmed — I verified with a complete comparison before drawing conclusions.

2. **Blank BDM list from a broken ternary (`app/index.html`):** Earlier AI-generated code introduced `bdmName: currentBdm ? (DATA.bdms.find(b => b.code === currentBdm) || {}).name || '',` without a `: ''` branch. This caused a `SyntaxError` that blocked the entire inline script from running, leaving the home screen empty. Caught by running `node --check` on the extracted inline script and fixed alongside adding a visible error fallback in `renderBdmScreen()`.

## Human Verification

- Manually checked billing comparisons (June vs July) against the supplied CSV files.
- Tested the visit-saving workflow end-to-end at mobile width (375px).
- Verified persistence: saved a visit, refreshed the browser, confirmed "Done" status remained.
- Verified all data counts: 820 outlets, 12 BDMs, 2,142 billing rows, 5,904 visit rows.
- Verified syntax of all Python (`app/build_data.py`, `data/audit.py`), external JS (`app/data.js`, `app/checklists.js`, `app/qrcode.js`), and inline scripts (`app/index.html`, `app/manager.html`).
- Verified `index.html` (BDM list rendering, `saveVisit()` validation, `#units-ordered-row` toggle) and `manager.html` (expandable cards, checklist names, `tel:` links, HTML escaping, open state across status changes) via Node `vm` tests.
- AI-generated code and recommendations were reviewed and tested before inclusion.

## Limitations

AI assistance does not guarantee correctness. Business assumptions, calculations, and application behavior were independently checked where possible.
