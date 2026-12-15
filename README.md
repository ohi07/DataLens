# DataLens

Explore a CSV in your browser with Streamlit, Pandas and Plotly. Start with the included fictional sales data, then upload your own file.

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
