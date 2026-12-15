# DataLens v0.3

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

## Hosting

For Streamlit Community Cloud, select ohi07/DataLens, branch main, entry point app.py and Python 3.11. Check the sample metrics and try a small test workbook before sharing. Uploaded data is processed on the host. Keep confidential datasets on a local installation. This repository runs a Streamlit server and has no Vercel adapter.
