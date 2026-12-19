# Budget Model and Rules
 
Source: the live Google Sheet "Expense Tracker" (Formulas, Constants and
Price Template tabs), read 2026-11-29, plus my own explanations.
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
| Emergency Fund Target | 203,910 | 6 x Needs total (33,985). Updated by hand, only when essentials change |
| Monthly Pay | 56,672 | |
| Planned Repayment | 6,892.61 | 124,067 over 18 months, Dec 2026 to May 2028; last updated 27 Nov 2026 |
 
## 3. Price Template (values as read from the sheet)
 
Needs total = 33,985: For Umma 15,000; Scooter 750; Rent 6,800; Misc 5,174;
Food 6,261.
 
Misc (monthly total 5,174): Facewash 285, Face Moisturizer 332, Suncreen
332, Toothpaste 139, Mouthwash 117, Bodywash 200, Hair serum 189, Heat
Protectant 567, Roll On Deodrant 238, Deodrant Spray 129, Handwash 128,
Detergent Liquid 154, Bathroom Cleaning 125, Water 520, Electricity Bill
250, Wifi Recharge 120, Mobile Recharge 349, Gym 1,000.
 
Non-monthly items (kept outside the monthly total, 1,780 in all): Shampoo
251, Conditioner 279, Lip balm 285, Perfume 700, Toilet Cleaner 68,
Bathroom Cleaner 117, Floor Cleaner 80.
 
Food (total 6,261): Chicken 2,600, Rice 300, Milk 475, Oats 499, Peanut
Butter 599, Cashew/Almond 500, Honey 70, Dates 718, Spices/Misc 500 (this
row covers onion, tomato, green chilli, ginger-garlic paste, oil, salt and
spices).
 
Wants: not visible in the read. TO CONFIRM from the sheet (the older file
said 4,020).
 
## 4. Formulas
 
- **Regular Savings** = Monthly Pay − Needs − Wants. Planned regular savings
  only; repayment is a separate line. (Sheet: Price Template B66.)
- **Allocated** (Tracker): typed each month (about 15.8k per the Formulas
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
 