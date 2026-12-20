# Expense Tracker App: Development Conventions
 
Last updated: 2026-12-20
 
## 1. Hard rules
 
1. The Google Sheet is the source of truth until switchover. Read only;
   never modify it from the app or from Claude.
2. Formulas and rules from `BUDGET_RULES.md` are implemented exactly
   as written. No redefinition. If a rule looks wrong, raise it here as a
   Decision before changing code.
3. Plan before code for each version: scope (PRODUCT.md), then data model,
   then stack, then implementation.
4. No version ships before its exit criteria (section 5) are met.
 
## 2. Versioning
 
- Milestones: `v1`, `v2`, `v3`, as in PRODUCT.md.
- Features carry IDs (`V1-01` ...). Use the ID in branch names, commit
  messages and the changelog: `V1-05: compute In Hand`.
- Release numbers follow SemVer (MAJOR.MINOR.PATCH). Start at `0.1.0`.
  While the app is being built and compared with the sheet, versions stay
  `0.x.y`: a new minor as each group of V1 features lands, a patch for
  fixes. Use `1.0.0-rc.1`, `-rc.2` during the parallel run, and `1.0.0`
  when the v1 exit criteria pass and I switch over. Milestone v2 ships as
  `2.0.0` (it changes the formula and savings model), v3 as `3.0.0`.
  Features and fixes inside a milestone bump minor and patch.
- Branching (solo): `main` is always runnable; work on `feat/V1-05-in-hand`
  and merge when done.
 
## 3. Documents
 
| File | Purpose | Changes when |
|------|---------|--------------|
| `PRODUCT.md` | Why, roadmap, feature status | Scope or status changes |
| `DEVELOPMENT.md` | Conventions, decisions, changelog | A decision is made or a release ships |
| `BUDGET_RULES.md` | Money rules and formulas (spec) | Only when my budgeting rules change |
 
Repo copy is canonical. After editing, re-upload to the Claude Project.
 
## 4. Decisions log
 
One entry per decision that changes scope, data model or rules. Newest first.
 
### D-015 (2026-12-20): Needs and Wants in the template
- Decision: Wants is the top-level Price Template parent named `Wants`;
  Needs is every other top-level monthly parent (For Umma, Scooter, Rent,
  Misc, Food in the sheet). The API finds Wants by that exact name. Regular
  Savings = Monthly Pay − Needs − Wants is computed from those two totals.
- Why: the sheet has no "Needs" parent, only five top-level parents plus
  Wants. A `kind` column would add a migration for no v1 benefit (v1 is
  personal and hardcoded). V2-09 replaces this with template-defined groups.
- API note: the API calls the parent column `parent_id`; the database
  column is `template_item_id` (D-012).

### D-014 (2026-12-20): Withdrawn is a table of amounts
- Decision: each amount taken out of savings is one row in `withdrawal`
  (`month_id`, `withdrawn_amount` > 0, optional `note`). Withdrawn for a
  month = the sum of its rows. The sheet's typed `=500+1200` is not stored.
- Why: exact, easy to audit and validate, and the app needs no expression
  parser (D-001). The month's Withdrawn matches the sheet because the sheet's
  expression is only a sum.
- Schema notes (0.2.0): a self-reference follows D-012, so the parent
  column of `template_item` and `month_item` is `template_item_id` /
  `month_item_id`. The user table is `app_user` (`user` is reserved in
  Postgres). Money columns are `numeric(14,2)`: only typed inputs are stored
  (constants, Allocated, Repayment, item amounts, entries, withdrawals), and
  every computed value stays exact in `domain/`.

### D-013 (2026-12-19): The app starts from zero spends
- Decision: the app starts with no spends or past months. Only the
  running balances (In Hand, Net Savings) are seeded, from the sheet as of
  the end of December 2026. The first app month is January 2027 and it is
  the parallel run. December and earlier stay in the sheet as the archive.
- Why: starting mid-month would mean copying the sheet's typed spends into
  the app. Balances are running totals, so they cannot start at zero
  without breaking the chain and the one-time 60,720.
- Supersedes the opening date in D-007 (30 Nov 2026).
 
### D-012 (2026-12-19): Database naming standard
- Decision: tables are singular snake_case. Every table has `id`,
  `created_at`, `updated_at`. Foreign keys are `<table>_id`. Money columns
  end in `_amount` and are `numeric(14,2)`. Booleans start with `is_`;
  period dates end in `_start` (`month_start`, always the 1st); timestamps
  end in `_at`. Ordering column is `sort_order`; the non-monthly flag is
  `is_monthly`. Computed values (balances, In Hand, Net Savings, Still
  Owed, Gap to Target) are never stored; `domain/` computes them on read.
- Why: one convention from the first migration avoids renames later.
 
### D-011 (2026-12-19): Login (v1)
- Decision: one user, created by a command-line script; no public
  sign-up. Password hashed with argon2. A successful login sets a signed
  token in an httpOnly cookie valid for 30 days. Login attempts are
  rate-limited. Cookies need the front end and API on subdomains of one
  domain; that is settled with the deployment plan.
- Why: the app holds financial data and will be on the internet.
 
### D-010 (2026-12-06): Constants are typed in v1
- Decision: Emergency Fund Target, Monthly Pay and Planned Repayment are
  typed constants in v1. The sheet computes the first as 6 x Needs total and
  the third as Still Owed ÷ months left; those become formulas when
  user-settable formulas arrive (V2-01).
- Why: keeps v1 to hardcoded savings formulas only. The sheet is used for
  reference values and tests, not to redefine the plan.
 
### D-009 (2026-12-06): Stack
- Decision: React + Vite front end as an installable PWA; FastAPI backend
  (Pydantic, SQLAlchemy 2.0, Alembic, pytest); Postgres. Budget logic lives
  in a pure Python `domain` module with no framework or database imports,
  tested against real sheet values; the front end shows numbers returned by
  the API and never re-implements formulas. Money is computed with exact
  arithmetic (`Fraction` or high-precision `Decimal`), stored as Postgres
  `numeric`, and rounded only for display. The API handles a single-user
  login in v1. The API and Postgres are hosted together on one platform in
  the same region; the platform and deployment are planned later.
- Why: Python + React is my daily stack; a separate backend keeps the
  formulas in one tested place; Postgres has an exact decimal type.
- Open: choose the host (Fly.io is a candidate; confirm Singapore
  availability) and set up scheduled backups (`pg_dump` to storage I control).
 
### D-008 (2026-11-29): Months left is a constant in v1
- Decision: months left for Repayment is hardcoded as a constant, as in the
  sheet. Proper planning (e.g. a plan end month) is V2-10.
 
### D-007 (2026-11-29): v1 data model
- Update: the opening date was changed by D-013.
- Decision: balances are derived from entries (each Tracker edit writes an
  entry; Balance = Allocated minus entries). The savings opening values are
  seeded from the sheet as of 30 Nov 2026 so the one-time 60,720 is never
  added again. Money is exact decimal, rounded only for display. The
  Price Template and constants tables are generic; the savings card is
  fixed and personal in v1 and becomes template-defined in v2 (V2-09).
- Why: entries make v2's spend log an extension, not a migration; seeding
  makes "added once" structural; unrounded decimals keep the parallel run
  exact (Planned Repayment is 125,278 ÷ 18).
 
### D-006 (2026-11-29): Rules are taken from the live sheet
- Decision: `BUDGET_RULES.md` is built from the live sheet (Formulas,
  Constants and Price Template tabs), not from the older Project rules file.
- Why: the old file was stale (Needs total, Misc, Food, Emergency Fund
  Target, Planned Repayment, the typical Allocated and the Regular Savings
  cell all differed). The sheet is the source of truth.
 
### D-005 (2026-11-29): Regular Savings, Allocated, Repayment and month income
- Decision: Regular Savings = Monthly Pay − Needs − Wants is a hardcoded
  formula (template values, non-monthly items excluded). A month's
  Allocated is prefilled with it and editable. Repayment is typed and is
  funded by trimming that month's Needs/Wants or by extra income. Each
  month has its own income, prefilled from Monthly Pay. The check is
  Total + Allocated + Repayment = month income.
- Why: Allocated usually equals Regular Savings but varies by month, and
  extra income and trims change the month's income and totals.
 
### D-004 (2026-11-29): Small scope cuts
- Decision: custom constants ("Add Constant") move to v2 (V2-07). Help, FAQ
  and T&C are cut. Profile in v1 is name plus History only.
- Why: with hardcoded formulas, only the three named constants are read, so
  extra constants would do nothing. Help/FAQ/T&C add screens with no value
  in a personal app.
 
### D-003 (2026-11-29): v1 Tracker shows top-level parents only; no show/hide
- Decision: the Tracker lists every top-level parent with Allocated and
  Balance plus a Total. Spending reduces the parent's balance directly.
  Children only define the parent's Allocated (sum). Child balances and
  tap-to-drill-down move to v2 (V2-06) with the spend log (V2-03). There is
  no show/hide toggle; grouping or collapsing rows is v2 (V2-08), display
  only.
- Why: per-item balances need per-item spend logging, which is v2. The sheet
  tracks balances only at parent level, so parent-level v1 compares
  one-to-one. A hidden row that still counts makes the visible rows
  disagree with the total; one that doesn't count breaks the budget
  identity.
 
### D-002 (2026-11-29): Months are snapshots of the Price Template
- Decision: the separate "Adding/Editing Breakdowns" screen is removed.
  Structure is defined once in the Price Template, a custom parent-child
  tree. Opening a month copies the template into it. Tracker edits change
  only that month; template edits change only future months. Non-monthly
  items carry a "not in monthly total" flag. Items have a nullable
  `formula` field for v2.
- Why: removes the monthly rebuild (the main reason for the app) while
  keeping past months immutable.
 
### D-001 (2026-11-29): Formulas hardcoded in v1
- Context: v1 originally included user-settable formulas.
- Decision: hardcode the savings formulas in code; only inputs (constants,
  allocations, months left) are settable. User-settable formulas and
  plain-words rendering move to v2 (V2-01, V2-02). In v2 a formula is set
  in the same form where an item is added to the Price Template.
- Why: a formula editor means a parser and evaluator with its own bugs, and
  the real formulas are few and fixed. Hardcoding also makes the sheet
  comparison trustworthy.
 
## 5. Parallel run and switchover
 
Exit criteria for v1:
 
1. App and sheet are both updated for one full calendar month, starting
   on the 1st with no spends logged (planned: January 2027).
2. Every day or two, compare these values for the month: In Hand,
   Net Savings, Still Owed, Gap to Target, Repayment. Tolerance: exact to
   the rupee.
3. Any mismatch is logged below, traced to the formula or the data entry,
   and fixed. The month counts only if the final comparison is clean.
4. The one-time 60,720 is confirmed to be counted exactly once.
5. Only then do I switch. The sheet stays untouched as an archive.
 
### Mismatch log
 
| Date | Metric | Sheet | App | Cause | Fixed? |
|------|--------|-------|-----|-------|--------|
|      |        |       |     |       |        |
 
## 6. Build order (v1, draft)
 
| Release | Content |
|---------|---------|
| 0.1.0 | `domain` module: Regular Savings, In Hand, Net Savings, Still Owed, Gap to Target, Repayment, identity checks; tests using real sheet values |
| 0.2.0 | Database schema and migrations; API for constants, template and month snapshots; login |
| 0.3.0 | React screens: Constants and Price Template |
| 0.4.0 | Tracker (spend card, in-place edit) and savings card |
| 0.5.0 | Profile and History; daily check; savings opening seeded from the sheet |
| 1.0.0-rc.1 | Start of the parallel run (section 5) |
 
## 7. Changelog
 
### Unreleased
- 0.2.0 step 1: FastAPI skeleton, settings from environment, `/health`
  route, local Postgres via docker-compose, one API test.

- 0.2.0 step 2: SQLAlchemy models, Alembic and the first migration (D-012
  naming, D-014 withdrawals), 5 schema tests against real Postgres.
 
- 0.2.0 step 3: constants API (GET, PUT) and Price Template API (tree with
  computed Allocated, Needs, Wants, Regular Savings; add, edit, move, delete),
  14 API tests (D-015).

### 0.1.0 (2026-12-19)
- V1-06: `domain` module (exact money, savings formulas, budget checks)
  with 14 tests from real sheet values. Target release 0.1.0.
- Planning: roadmap and conventions drafted.
- Planning: stack chosen (D-009).
- Planning: v1 scope revised (D-002 to D-008, D-010): template-snapshot months,
  top-level Tracker only, drill-down and custom constants moved to v2.
 