# Refreshing Operations (the dashboard)

The page is Performance Factory's FY27 group review layout in black and gold, plus
year-end sliders, a salaries section and a separate incoming jobs page.

Files that go into the artifact:

- `index.html`: the main page (layout only, no numbers)
- `jobs.html`: the incoming jobs page, with a slider per job and CT/JHB buttons
- `data.js`: every number the two pages show
- `logo.png`: The Refinery logo in gold

## Daily: incoming jobs from the budget sheet

Incoming revenue only ever comes from the top block of the **Incoming Revenue** tab
(Lead List Summary, Invoiced, and the Studio / Job Name / Status / Total Remaining list).
Nothing else in the sheet feeds the forecast.

1. Download the budget sheet as .xlsx (Google Drive export).
2. `python3 -I tools/sheet_import.py "<the xlsx>" .` writes `jobs.json` and `budget.json`.
3. Put today's bank balances from Xero (cash position report, both companies) in `cash.json`.
4. `python3 -I tools/refresh_data.py` folds all three into `data.js`.
5. Republish index.html, jobs.html, data.js and logo.png.

## Monthly: actuals from Xero

The actuals in `data.js` are kept account by account (`D.accm`), in Performance
Factory's categories. Every other figure (FY totals, trailing windows, the charts,
budget against actual, the year-end readings) is rebuilt from those by
`tools/xero_months.py`.

1. Pull each company's P&L by account from Xero for the month(s) to update and save
   them like `xero/pl_2026-10_11.json` (one value per month, income and costs both positive).
2. `python3 -I tools/xero_months.py xero/<file>.json 2026-10 2026-11`
   It first checks its formulas reproduce what is already there, then swaps in Xero's
   figures and rebuilds everything. It stops if Xero has an account the report has no
   category for.
3. `python3 -I tools/refresh_data.py`, then republish.

Adding a new month (December onwards) also means extending `ordM` and the month
series by one; that is not automated yet.

October and November 2026 were brought in line with Xero on 19 December 2026.

`tools/make_page.py` is the one-off script that turned Performance Factory's HTML into
`index.html` (gold theme, logo, sliders, salaries). Only needed if they send a new template.
