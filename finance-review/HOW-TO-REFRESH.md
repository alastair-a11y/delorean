# Refreshing the money check

The page (`index.html` + `app.js`) never needs editing for a refresh. All the numbers live in two files:

| File | What's in it | Where it comes from |
|---|---|---|
| `data.json` | Monthly and quarterly P&L, month-end and weekly cash, debtors, payables, December so far, recurring invoices | Xero, both companies (Cape Town and Johannesburg) |
| `jobs.json` | Incoming jobs: scheduled cash, won jobs, bids | The **Incoming Revenue** tab of *The Refinery Budget FY27 & 28* |

## The easy way

Open a Claude session on this repo and say **"refresh the dashboard"**. Claude re-pulls Xero for both companies, downloads the budget sheet, rebuilds both files and republishes the page.

## Jobs only (no Xero needed)

1. Download the budget sheet from Google Sheets as .xlsx.
2. Run:

```bash
python3 -I finance-review/tools/sheet_jobs.py "The Refinery Budget FY27 & 28.xlsx" > finance-review/jobs.json
```

3. Republish the artifact with the new `jobs.json`.

Slider settings on the jobs page are kept in each person's browser, matched by job name, so they survive a refresh. A renamed job starts again from its default chance.

## What a Xero refresh pulls

For each company (Cape Town `70d7ae1b-…`, Johannesburg `76bec4bd-…`):

- Profit and loss for each closed month since April 2025, plus FY24 and FY25 by quarter
- Profit and loss for this month so far, against the same days last year
- Cash position at each month end and each Saturday for the last seven weeks
- Balance sheet for the last two weeks (to explain big cash moves, such as loan repayments)
- Aged receivables (every unpaid invoice) and aged payables
- Top customers this financial year
- Repeating invoices and bills
- Johannesburg invoices to Searle Street (billing between the companies, taken out of group totals)

When the financial year rolls over (1 April 2027), the month lists in `data.json` move on a year and `FYEND` in `app.js` changes to `2028-03`.
