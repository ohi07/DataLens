from pathlib import Path

from visuals import chart, pdf_report

import plotly.express as px
import streamlit as st

from analysis import parse, profile, workbook, read_sheet, clean, outliers, export_csv

st.set_page_config(page_title="DataLens", layout="wide")
st.sidebar.title("Data source")
st.sidebar.text("Files are sent to the server running this app. Run locally for private data. Review exports before sharing.")
upload = st.sidebar.file_uploader("CSV or Excel · 20 MB max", type=["csv", "xlsx"])
st.title("DataLens")
if upload is None:
    st.text("DEMO  /  Retail sales in Bangladesh · Upload a file to replace this sample.")
    df = parse(Path(__file__).with_name("demo.csv").read_bytes())
elif upload.name.lower().endswith(".xlsx"):
    try:
        with workbook(upload.getvalue()) as book:
            sheet = st.sidebar.selectbox("Worksheet", book.sheet_names)
            df = read_sheet(book, sheet)
    except ValueError:
        st.error("Check the workbook size, selected sheet and column headers.")
        st.stop()
    except Exception:
        st.error("Cannot read this workbook. Choose a valid, unencrypted XLSX.")
        st.stop()
else:
    options = {"Comma": ",", "Semicolon": ";", "Tab": "\t", "Pipe": "|"}
    sep = st.sidebar.selectbox("Delimiter", list(options))
    encoding = st.sidebar.selectbox("Encoding", ["utf-8-sig", "cp1252", "latin1"])
    try:
        df = parse(upload.getvalue(), options[sep], encoding)
    except (ValueError, UnicodeError):
        st.error("Check the delimiter, encoding and file contents.")
        st.stop()
    st.text(upload.name)
    if len(df.columns) == 1:
        st.info("Only one column detected. Check the delimiter if you expected more.")

st.sidebar.header("Clean data")
missing = st.sidebar.selectbox("Missing values", ["Keep", "Drop incomplete rows", "Fill numeric medians"])
dedup = st.sidebar.checkbox("Remove repeated rows")
original = len(df)
df = clean(df, missing, dedup)
st.sidebar.text(f"{len(df):,} of {original:,} rows retained · Changes apply to all tabs.")
if df.empty:
    st.warning("Cleaning removed every row. Change the missing value setting.")
    st.stop()
st.sidebar.download_button("Export current CSV", export_csv(df),
                           "datalens.csv", "text/csv")
flags = outliers(df)
report = profile(df)
report["IQR flags"] = flags.sum()
duplicates = df.duplicated()
metrics = st.columns(4)
for box, label, value in zip(metrics, ["Rows", "Columns", "Empty cells", "Repeated rows"],
                             [*df.shape, report["Missing"].sum(), duplicates.sum()]):
    box.metric(label, f"{value:,}")
worst = report["Missing %"].idxmax()
if report.loc[worst, "Missing"] > 0:
    st.text(f'Highest missing share · {worst} ({report.loc[worst, "Missing %"]:.2f}%)')

explore, builder, quality, preview = st.tabs(["Explore", "Chart builder", "Column report", "Rows"])
numeric = df.select_dtypes(include="number").columns.tolist()
with explore:
    field = st.selectbox("Distribution", df.columns.tolist())
    series = df[field].dropna()
    if series.empty:
        st.info("This column has no populated values.")
    elif field in numeric:
        st.plotly_chart(px.histogram(x=series.to_numpy(), labels={"x": field},
                                     color_discrete_sequence=["#087F73"]))
    else:
        counts = series.value_counts().head(15).sort_values()
        fig = px.bar(x=counts.values, y=counts.index, orientation="h",
                     labels={"x": "Rows", "y": field}, title="Most frequent values")
        fig.update_yaxes(type="category")
        st.plotly_chart(fig)
    if len(numeric) >= 2:
        st.header("Pearson correlation")
        selected = st.multiselect("Numeric columns", numeric, default=numeric[:6],
                                  max_selections=12)
        if len(selected) >= 2:
            corr = df[selected].corr()
            st.plotly_chart(px.imshow(corr, zmin=-1, zmax=1, text_auto=".2f",
                                      color_continuous_scale="RdBu_r"))
            st.text("Blank cells indicate undefined correlations. Each pair uses complete observations.")
with builder:
    if not numeric:
        st.info("Choose data with at least one numeric column to build charts.")
    else:
        left, middle, right = st.columns(3)
        kind = left.selectbox("Chart", ["Mean by group", "Scatter", "Line"])
        x = middle.selectbox("X axis", df.columns.tolist())
        y = right.selectbox("Y axis", numeric, index=len(numeric)-1)
        custom = chart(df, kind, x, y)
        if custom is None:
            st.info("No complete pairs for these columns.")
        else:
            st.plotly_chart(custom, key="custom")
with quality:
    st.download_button("Download PDF summary",
                       pdf_report(report, len(df), duplicates.sum(), missing, dedup),
                       "datalens.pdf", "application/pdf")
    st.dataframe(report)
    st.download_button("Download column report", export_csv(report, include_index=True),
                       "column_report.csv", "text/csv")
with preview:
    mode = st.radio("Show", ["All", "With missing values", "Repeated copies", "Potential outliers"], horizontal=True)
    masks = {"Repeated copies": duplicates, "With missing values": df.isna().any(axis=1),
             "Potential outliers": flags.any(axis=1)}
    rows = df if mode == "All" else df[masks[mode]]
    st.text("Potential outliers fall beyond 1.5 × IQR from either quartile in any numeric column.")
    st.text(f"{len(rows):,} matching rows · preview limited to 500")
    st.dataframe(rows.head(500))
