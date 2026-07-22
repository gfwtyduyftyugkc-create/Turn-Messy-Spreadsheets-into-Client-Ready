# ReportForge

Turn messy CSV/Excel sales exports into professional PDF reports and formatted
Excel workbooks in seconds. Built with Python + Streamlit.

**Who it's for:** accountants, e-commerce store owners, and anyone who wastes
hours manually cleaning spreadsheets before reporting.

## What it does

1. **Upload** a raw CSV/Excel file (junk header rows, `$1,234.50` values,
   duplicates, blank rows, mixed date formats - all handled).
2. **Auto-detects** your columns (date, product, quantity, price, total,
   customer, category, region) - user can adjust the mapping.
3. **Generates** a branded PDF report (KPIs, monthly revenue chart, top
   products/customers, category & region breakdowns) plus a formatted Excel
   workbook with a Summary sheet and the cleaned data.

## Run locally

```
pip install -r requirements.txt
streamlit run app.py
```

Test with the included sample: `sample_data/messy_sales.csv`
(regenerate it with `python sample_data/make_sample.py`).

Run the automated smoke test: `python test_pipeline.py`

## Monetization setup (Gumroad)

The app gives **3 free reports per session**, then requires a license key.

1. Create a product on [Gumroad](https://gumroad.com) (e.g. "$19 - lifetime license").
2. In the product settings, enable **"Generate a unique license key per sale"**.
3. Copy the **product ID** from the product's settings page.
4. Configure the app:
   - Locally: set the environment variable `GUMROAD_PRODUCT_ID=<your id>`
   - On Streamlit Cloud: add to app **Secrets**:
     ```toml
     GUMROAD_PRODUCT_ID = "your-product-id"
     ```
5. In `app.py`, replace the `https://gumroad.com` placeholder in the sidebar
   "Buy a license" button with your actual product URL.
6. Optional: change the free limit with `FREE_REPORTS=5`.

License keys are verified against the Gumroad License API
(`api.gumroad.com/v2/licenses/verify`); refunded purchases and cancelled
subscriptions are rejected automatically.

## Deploy for free (Streamlit Community Cloud)

1. Push this folder to a GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) -> New app -> pick the
   repo, set main file to `app.py`.
3. Add `GUMROAD_PRODUCT_ID` in the app's Secrets.
4. You get a public URL you can put on Gumroad, TikTok, Twitter, etc.

## Project layout

```
app.py                  Streamlit UI (upload -> map columns -> report)
core/cleaner.py         File loading, header detection, column mapping, cleaning
core/analyzer.py        KPIs and breakdowns
core/pdf_report.py      PDF generation (fpdf2 + matplotlib charts)
core/excel_report.py    Formatted Excel workbook (openpyxl)
core/license.py         Free-tier limit + Gumroad license verification
sample_data/            Demo messy CSV + generator + sample outputs
test_pipeline.py        End-to-end smoke test
```

## Known limitations (v1)

- Free-report counter is per browser session (resets on refresh). Good enough
  for launch; move to server-side tracking if abuse becomes a problem.
- Reports are in English; currency symbols are stripped rather than detected.
- One sheet per Excel file is analyzed (the first).
