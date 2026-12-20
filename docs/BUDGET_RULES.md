# Budget Model and Rules

Source: the live Google Sheet "Expense Tracker" (Formulas, Constants and
Price Template tabs), read 2026-12-06 (full export), plus my own explanations.
The sheet wins over this file. If they disagree, fix this file and log a
Decision in DEVELOPMENT.md. Implement the formulas exactly as written.

## 1. How I budget

- A new monthly block is built at the start of each month. Its header holds
  the month's income.
- Left side: allocations for Needs (For Umma, Scooter, Rent, Misc, Food) and
  Wants, each with an Allocated and a Balance (unspent amount).
- Left Total + Allocated + Repayment = the month's income.
- Each month I also check Pay − Needs − Wants >= Allocated + Repayment, and
  trim Needs or Wants if not.
- Right side (Savings block), one value per row: Allocated, Repayment,
  Withdrawn, In Hand, Net Savings, Still Owed, Gap to Target.

## 2. Constants (values as read from the sheet)

| Constant | Value | Notes |
|----------|-------|-------|
| Emergency Fund Target | 203,790 | Typed in v1. The sheet computes it as 6 x Needs total (33,965); it becomes a formula in v2 |
| Monthly Pay | 56,672 | |
| Planned Repayment | 6,959.89 | Typed in v1. The sheet computes it as Still Owed of the first November block (125,278) ÷ 18; Dec 2026 to May 2028; last updated 27 Nov 2026; becomes a formula in v2 |

## 3. Price Template (values as read from the sheet)

Needs total = 33,965: For Umma 15,000; Scooter 750; Rent 6,800; Misc 5,154;
Food 6,261.

Misc (monthly total 5,154): Facewash 285, Face Moisturizer 332, Suncreen
332, Toothpaste 139, Mouthwash 117, Bodywash 200, Hair serum 189, Heat
Protectant 567, Roll On Deodrant 179, Deodrant Spray 168, Handwash 128,
Detergent Liquid 154, Bathroom Cleaning 125, Water 520, Electricity Bill
250, Wifi Recharge 120, Mobile Recharge 349, Gym 1,000.

Non-monthly items (kept outside the monthly total, 1,780 in all): Shampoo
251, Conditioner 279, Lip balm 285, Perfume 700, Toilet Cleaner 68,
Bathroom Cleaner 117, Floor Cleaner 80.

Food (total 6,261): Chicken 2,600, Rice 300, Milk 475, Oats 499, Peanut
Butter 599, Cashew/Almond 500, Honey 70, Dates 718, Spices/Misc 500 (this
row covers onion, tomato, green chilli, ginger-garlic paste, oil, salt and
spices).

Wants (total 5,976): Outside Food 4,400 (250 x 4 x 4 + 100 x 4), Youtube
Premium 89, Netflix 199, JioHotstar 149, Spotify 139, Fun Money 1,000.
The sheet's own item amounts are sometimes formulas (e.g. Chicken =
130 x 5 x 4, Milk = 95 x 5, Dates = 359 x 2). A month's Wants can differ
from the template (the latest block uses 5,956).

## 4. Formulas

- **Regular Savings** = Monthly Pay − Needs − Wants. Planned regular savings
  only; repayment is a separate line. (Sheet: Price Template B67, labelled "Amount*" with the note that Allocated may go up or down.)
- **Allocated** (Tracker): typed each month (about 16.7k per the Formulas
  tab). It is my regular savings and usually equals Regular Savings, but can
  be higher or lower in a month.
- **Repayment** (Tracker): typed each month. The amount paid back to savings
  under the recovery plan, on top of Allocated. It is funded by trimming that
  month's Needs or Wants, or by external income above my pay. Current amount
  is in Constants (Planned Repayment). If a withdrawal raises Still Owed,
  recompute it.
- **Withdrawn** (Tracker): a log of amounts taken out of savings, typed like
  `=500+1200`.
- **In Hand** = last In Hand + Allocated + Repayment − Withdrawn. The real
  cash in savings.
- **Net Savings** = last Net Savings + Allocated. It includes money I still
  owe back to savings.
- **Still Owed** = Net Savings − In Hand.
- **Gap to Target** = Emergency Fund Target − In Hand, never below 0.

## 5. Behaviours and notes

- A withdrawal lowers In Hand and raises Still Owed. Net Savings does not
  change.
- Net Savings in November includes the one-time 60,720 (total withdrawn
  June to September 2026). Added once. Do not add it in later months.
- Start investing the regular savings only once In Hand reaches the target
  (Gap to Target = 0), NOT when Net Savings does. Net Savings passes the
  target earlier because it includes Still Owed.
- Emergency Fund Target changes only when essentials change, and I update it
  by hand.

## 6. Recovery plan

- Repayment each month = Still Owed ÷ months left. Recompute whenever a
  withdrawal changes Still Owed.
- Extra income, if any, goes to Repayment.

## 7. Reference values for tests (from the sheet, read 2026-12-06)

October block (income 57,738), the opening point for the chain:
Allocated 19,897; Repayment 0; Withdrawn 32,967; In Hand 32,164;
Net Savings 65,131; Still Owed 32,967; Gap to Target 171,626.

First November block (income 56,725), including the one-time 60,720:
- Inputs: Allocated 23,405; Repayment 7,465; Withdrawn 39,056.
- Expected: In Hand 23,978; Net Savings 149,256; Still Owed 125,278;
  Gap to Target 179,812.

December block (income 56,674; mislabelled "November - 56674" in the
sheet), no one-time amount added:
- Inputs: Allocated 16,700; Repayment 0; Withdrawn 0.
- Expected: In Hand 40,678; Net Savings 165,956; Still Owed 125,278;
  Gap to Target 163,112.

Budget identity: Total + Allocated + Repayment = the month's income.
- First November block: Allocated was 20,072 when the block was built, so
  29,188 + 20,072 + 7,465 = 56,725 exactly. After extra income arrived I
  raised Allocated by 3,333 to 23,405; that extra income belongs in the
  month's income (V1-12), which makes it 60,058.
- December block: 39,972 + 16,700 + 0 = 56,672 against income 56,674. The
  2 is rounding of the typed Allocated. Show such a difference, do not
  treat it as an error.