# DataLens v0.8

**[Open DataLens live](https://datalens-opal.vercel.app)** · Explore CSV and Excel files directly in your browser.

[Deploy the browser app on Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fohi07%2FDataLens)

## Browser dashboard

Run `npm ci` and `npm run dev` at the repository root using Node 22.12+ or Node 24. The production site is connected to `ohi07/DataLens` on Vercel. Pushes to `main` trigger a production build. For your own deployment, import your fork with the repository root set to `./` and keep the included `vercel.json`. Build with `npm run build` and serve dist. No API keys, database, or upload endpoints are needed.

- **0.8** Choose a worksheet in an XLSX workbook, inspect numeric histograms and a Pearson correlation heatmap, then select **Print / Save PDF** and choose Save as PDF. Reports reflect the current filters and exclude raw preview rows. Heatmaps use the first eight numeric columns and first 5,000 filtered rows. Blank cells and constant fields may leave a correlation undefined.
- **0.4** Light and dark themes, search, exact column matching, incomplete row filtering, duplicate removal, and CSV export. Export adds a protective apostrophe to formula-like fields, including negative numbers.
- **0.5** Frequency bars, missingness, quartiles, means, medians, and IQR warnings for filtered rows.
- **0.6** Ordinary least squares with one predictor, Pearson correlation and standardized k-means with 2–4 clusters. Uses the first 5,000 complete numeric pairs after filtering. Cluster counts follow teal, orange, purple and pink. R² describes the displayed sample only. Results are exploratory and sensitive to row ordering and outliers.
- **0.7** Static Vite build with Papa Parse and Canvas. The browser reads UTF-8 CSVs locally. Reloading clears your session. Comma, tab, pipe and semicolon delimiters are detected automatically. Use unique headers. Limits are 20 MiB, 200 columns and one million cells. Parsing runs on the main thread and large files may briefly freeze the tab. Use trusted XLSX files only. Compressed workbooks may expand significantly in memory. Formula values depend on cached results. Use the Python app for median imputation, custom Plotly charts and direct PDF downloads.

For a portable single-file build run `npm run standalone` and open `dist/index.html`. Use the default build for Git deployments.

Run `npm test` for data tests. For optional end-to-end tests run `npm run build`, `python -m pip install playwright openpyxl`, `python -m playwright install chromium`, then `python smoke.py`.

## Python edition

Explore a CSV or Excel workbook in your browser with Streamlit, Pandas and Plotly. Start with the included fictional sales data, then upload your own file. Only upload data you trust to a hosted instance.

## Windows PowerShell

From the extracted DataLens folder, run these once with Python 3.11 installed.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Launch from the same folder each time.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

## Linux and macOS

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Run `python -m unittest -v` using the virtual environment's Python to test parsing and dashboard interactions.

## Reading the dashboard

The demo has 10 rows, four columns, one empty sales cell and one repeated row. Choose Units for a histogram. Open Rows and select Repeated copies to inspect the second occurrence. The column report exports summary statistics as a CSV. The 50% column is the median.

- Use a header row and a file up to 20 MB. Processing runs in memory on the Streamlit server. Run locally for private data.
- Empty fields count as missing. Literal NA remains text. Pandas infers numbers, so identifiers with leading zeros can change. Duplicate counts compare parsed values and exclude the first occurrence.
- Charts omit missing values. Category charts show up to 15 values. Correlation uses up to 12 numeric columns and does not establish causation.
- The report includes source column names. Import untrusted reports as text in spreadsheet tools to avoid evaluating formulas.

## What's new

### v0.3

Chart builder offers scatter and line charts in file order (first 5,000 complete pairs) and a bar chart of the top 20 group means. Column report includes a paginated PDF with cleaning settings and quality counts. PDF labels use Helvetica and may be shortened or lose non-Latin characters. Use the UTF-8 report CSV for full labels.

### v0.2

Upload XLSX workbooks and select a worksheet (50 MB expanded archive limit). Cleaning controls apply immediately. Drop incomplete rows or fill numeric gaps with column medians before optionally removing duplicates. Entirely missing columns have no median. Reset to Keep and uncheck duplicate removal to restore the original view. Export current CSV includes every retained row. Treat all CSV exports as untrusted when opening in spreadsheet software.

IQR flags highlight numeric values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR. Inspect flagged rows before deciding whether they are errors. Flags never remove data.

## Streamlit hosting

For Streamlit Community Cloud, select ohi07/DataLens, branch main, entry point app.py and Python 3.11. Check the sample metrics and try a small test workbook before sharing. Uploaded data is processed on the host. Keep confidential datasets on a local installation. The Streamlit server runs separately from the static Vercel app.
