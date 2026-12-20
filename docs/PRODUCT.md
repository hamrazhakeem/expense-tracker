# Expense Tracker App: Product
 
Status: building v1 (0.1.0 released; 0.2.0 in progress)
Owner: Captain (solo)
Last updated: 2026-12-20
 
The sheet "Expense Tracker" stays the source of truth until the app passes
the parallel run in DEVELOPMENT.md. Budget rules and formulas live in
`BUDGET_RULES.md` (built from the live sheet). This doc never
redefines them.
 
---
 
## 1. Why
 
- **Flexibility.** Today I rebuild the whole monthly breakdown every month.
  I want to define the structure once (the Price Template) and have each
  month created from it, with every past month kept as history.
- **Reuse.** Values that don't change each month (Still Owed, Emergency
  Target, Monthly Pay, Planned Repayment) live once as globals/constants.
  Repayment reads them instead of me retyping.
- **Logging is awkward on mobile.** In the sheet I swipe left, tap the row,
  then edit. I want item and value visible in the viewport at once, with
  Allocated shown as a grey preview.
- **Visibility.** I can reduce a balance today, but at month end I can't see
  how much went where versus its budget. I want under/overspend per item.
- **Automation.** I currently ask Claude every day or two to read the sheet,
  diff it, validate the numbers and recompute repayment. The app should do
  this itself.
 
## 2. Principles
 
1. Minimal and reliable over clever. No defensive complexity.
2. The sheet's formulas are the spec. Implement exactly as written.
3. History is immutable: changing the template or the current month never
   rewrites past months.
4. Every number the app shows must be reproducible against the sheet.
5. Display never changes totals. Nothing on screen may be hidden in a way
   that makes the visible rows disagree with the total.
 
**Direction.** v1 is deliberately personal: it is hardcoded to my own
savings model. From v2 the app should work for other people too: generic
items and values instead of fixed fields, a user-defined savings group, and
user-defined formulas.
 
---
 
## 3. Pages (v1)
 
| Page | What it does |
|------|--------------|
| Tracker | Current month: spend card (top-level parents with Allocated and Balance, plus Total) and savings card. Edit values in place. |
| Price Template | Custom parent-child tree of budget items. Defines the structure every new month starts from. |
| Constants | Edit Emergency Fund Target, Monthly Pay, Planned Repayment. |
| Profile | Name, and History (read-only past months). Menu entry point to Constants and Price Template. |
 
There is no separate "add/edit breakdown" page. Structure is defined in the
Price Template; month-level changes are made on the Tracker.
 
## 4. Data model concepts (v1)
 
- **Price Template:** a tree. Each item has a name, a parent (or none for
  top level), an amount (for leaves), an optional note, and a flag
  "not in monthly total" for non-monthly items (shampoo, conditioner, lip
  balm, perfume, cleaners). A parent's Allocated is the sum of its children;
  an item with no children holds its own amount.
- **Month snapshot:** opening a month copies the template into that month.
  Edits on the Tracker change only that month. Edits to the template affect
  only months not yet created.
- **Constants:** a fixed, editable set in v1 (the three named above).
- **Month income:** each month has its own income, prefilled from the
  Monthly Pay constant.
- **Regular Savings:** computed (Monthly Pay − Needs − Wants), never stored
  as typed data. A month's Allocated is prefilled with it and can be edited
  up or down.
- **Repayment:** typed per month. It is funded by trimming that month's
  Needs or Wants (edited on the Tracker) or by extra income.
- **Items carry a nullable `formula` field from the start,** unused in v1,
  so v2 needs no restructuring.
- **Balances are derived.** Each edit on the Tracker writes an entry against
  the parent; Balance = Allocated minus the sum of its entries. In v2 the
  same entries gain item-level attribution (the spend log).
- **Savings opening.** The app starts from the sheet's In Hand and Net
  Savings as of the end of December 2026, with no spends logged. The first
  app month is January 2027. The one-time 60,720 is already inside the
  carried balances, so it is never added again.
- **Money** is stored as exact decimals and rounded only for display.
- **Savings card is fixed in v1** (Allocated, Repayment, Withdrawn and the
  formulas). In v2 it becomes a template-defined group (V2-09).
 
---
 
## 5. Roadmap
 
Versions are milestones. Each feature has an ID (`V1-01`) used in commits,
issues and the changelog. Status: `todo` / `doing` / `done` / `moved`.
 
### v1: Replace the sheet (match its numbers)
 
Goal: run beside the sheet for a full month with identical results.
 
| ID | Feature | Status |
|----|---------|--------|
| V1-01 | Price Template: custom parent-child tree; parent Allocated = sum of children; "not in monthly total" flag; optional notes | todo |
| V1-02 | Month snapshots: the current month is created from the template when opened; no manual breakdown building; edits on the Tracker affect only that month; past months are read-only | todo |
| V1-03 | Constants screen: edit Emergency Fund Target, Monthly Pay, Planned Repayment | todo |
| V1-04 | Global values reused across months (e.g. Still Owed carried forward, Repayment reading the constant) | todo |
| V1-05 | Savings card per month: Allocated (prefilled with Regular Savings, editable), Repayment (typed), Withdrawn (a log of amounts, one row each; see D-014)`, In Hand, Net Savings, Still Owed, Gap to Target | todo |
| V1-06 | Formulas **hardcoded in code**, exactly as in the Formulas tab: Regular Savings (Monthly Pay − Needs − Wants, from the template, excluding non-monthly items), In Hand, Net Savings, Still Owed, Gap to Target, including the one-time 60,720 in Net Savings (added once, in November) | done |
| V1-07 | Tracker spend card: all top-level parents shown, each with Allocated (grey preview) and Balance, plus a Total row; name and balance visible with no horizontal swipe; tap to edit the balance (reduces the parent directly) | todo |
| V1-08 | Optional note on any row | todo |
| V1-09 | Daily check: "what changed since last snapshot" plus validation that In Hand, Net Savings, Still Owed and Gap to Target match the rules, and the month's budget identities (Total + Allocated + Repayment = month income; Pay − Needs − Wants ≥ Allocated + Repayment); a small difference, such as rounding in a typed Allocated, is shown, not treated as an error | todo |
| V1-10 | Recompute Repayment = Still Owed ÷ months left whenever a withdrawal changes Still Owed; months left is a hardcoded constant, as in the sheet | todo |
| V1-11 | Profile: name, History of past months | todo |
| V1-12 | Month income: its own field, prefilled from Monthly Pay and editable; extra income is added here and goes to Repayment | todo |
| V1-13 | Login: one user, no public sign-up, session cookie (see D-011) | todo |
 
Not in v1: user-editable formulas, adding custom constants, child balances
and drill-down, per-transaction spend logs, show/hide of parents, Help/FAQ/
T&C, bank/UPI integration, encryption beyond platform defaults.
 
### v2: Know where the money went
 
| ID | Feature | Status |
|----|---------|--------|
| V2-01 | User-settable formulas, set in the same form where an item is added to the Price Template (no separate tagging page); items without a formula just take a value | moved from v1 |
| V2-02 | Raw formula auto-rendered as plain words, so formulas are never documented separately | todo |
| V2-03 | Spend log: every amount recorded against an item, with date | todo |
| V2-04 | Logging flow: pick level 1 (Misc / Food / Wants), then the item | todo |
| V2-05 | Month-end report: spent vs budget per item, underspend or overspend | todo |
| V2-06 | Tracker drill-down: tap a parent to see its children with balances (built on the spend log) | moved from v1 |
| V2-07 | Add custom constants, usable in formulas | moved from v1 |
| V2-08 | Collapse or group rows on the Tracker (display only; totals never change) | todo |
| V2-09 | Savings group defined in the Price Template like any other group: items are inputs or formulas, formulas can read the previous month's value; replaces the fixed savings card | todo |
| V2-10 | Months left for Repayment planned properly (e.g. derived from a plan end month) | todo |
 
### v3: Guidance and automation
 
| ID | Feature | Status |
|----|---------|--------|
| V3-01 | On overspend: show which items I can't buy | todo |
| V3-02 | On underspend: suggest moving it to savings or spending on other items | todo |
| V3-03 | Budget discipline score (shown on Profile) | todo |
| V3-04 | Monthly budget health (shown on Profile) | todo |
| V3-05 | UPI / bank automation | todo |
| V3-06 | Encryption of stored data | todo |
 
Help, FAQ and T&C are not planned.
 
---
 
## 6. Open questions
 
- Deployment: where to host the API and Postgres together, and how.
  Planned later (see D-009). Fly.io is a candidate; check that its managed
  Postgres is available in Singapore.
- v2: does the savings group need its own page, or does it live in the
  Price Template as a second kind of group? (Leaning: Price Template.)
 
## 7. Changes to this doc
 
Edit here first, then re-upload to the Claude Project. Log scope moves in
DEVELOPMENT.md under Decisions.
 