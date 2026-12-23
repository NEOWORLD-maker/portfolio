---
name: "cash-flow-forecast"
description: "Use it to forecast cash week by week and spot liquidity gaps early with the 13-week model: 'will we make it to the end of the month?', 'cash flow forecast', 'how much cash will we have', 'do we need financing?', 'when can I pay this'. Delivers the forecast, the lowest cash point and the levers to pull. Not for chasing a specific customer's overdue invoice."
metadata:
  author: "NEOWORLD-maker"
---

# Cash flow forecast

> Author: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Goal: know 13 weeks ahead when cash could run short, by how much, and what to do before it happens. Profit doesn't pay invoices; cash does.

## Modes
- **13 weeks** (default): weekly forecast using the direct method.
- **Annual by month**: for budgeting and bank negotiations.
- **Scenarios**: base, pessimistic and stress cases on top of the forecast.

## 1. Starting point
Actual bank balance today, available credit lines and their limits, and debt with its maturities.

## 2. Cash in (week by week)
- Outstanding invoices: by customer, with the due date adjusted to how they really pay (if a customer pays at 75 days on 60-day terms, use 75).
- Future sales: sales forecast × average days to collect.
- Other: tax refunds, grants, asset sales.

## 3. Cash out
- Payroll and social security contributions on their dates.
- Suppliers: invoices received and planned purchases on their due dates.
- Taxes on their actual calendar.
- Rent, loans (principal and interest), leases, insurance.
- One-off payments: investments, extra salary payments, bonuses.

## 4. Analysis
- Closing balance per week and the **lowest point** with its date.
- Recommended minimum cushion: 4-6 weeks of fixed payments.
- Pessimistic scenario: collections 20% later and sales 15% lower. Stress: on top of that, the largest customer doesn't pay during the period.

## 5. Levers (in order of cost)
1. Collect sooner: chase overdue invoices, early-payment discount, deposits.
2. Pay later by agreement: negotiate terms with suppliers.
3. Cut or postpone non-critical spending and investment.
4. Release stock.
5. Financing: credit line, reverse factoring, factoring, loan. Ask for it before you need it.

## Response format
1. **Summary**: cash today, lowest point (date and amount), weeks below the cushion.
2. **13-week table**: opening balance, cash in by type, cash out by type, closing balance.
3. **Scenarios** with their lowest point.
4. **Action plan**: levers with amount, week and owner.
5. **Assumptions** used.
6. **Accuracy**: compare forecast and actuals every week and adjust (healthy variance: under 10%).

## Before delivering
- Does opening balance + cash in − cash out = closing balance in every week? Recalculate.
- Have you used actual payment dates rather than invoice dates?
- Are taxes and extra salary payments included?

## Rules
- If information is missing, ask only what would change the result (3 questions at a time at most); for everything else, move ahead with labeled assumptions.
- Don't make up figures: if they are missing, leave the row with a labeled assumption.
- If the lowest point is negative, say so in the first line.

## Tool
If the user wants to play with the numbers, recommend the repository's [13-week cash flow tool](../../herramientas/tesoreria-13-semanas/index.html) (it opens in Spanish): fill in cash in and cash out by week and it shows the lowest cash point. It runs in the browser, offline.
