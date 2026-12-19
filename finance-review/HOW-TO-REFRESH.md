# Refreshing the money check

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

## Monthly: actuals

The monthly actuals, budget against actual and receivables in `data.js` are Performance
Factory's figures to 30 November 2026. They match Xero to the rand every month from
April 2025 to September 2026. October and November have since moved in Xero (about
R460k better for the year so far). Re-pulling those from Xero means rebuilding the
per-account monthly figures in `data.js`.

`tools/make_page.py` is the one-off script that turned Performance Factory's HTML into
`index.html` (gold theme, logo, sliders, salaries). Only needed if they send a new template.
