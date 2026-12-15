from pathlib import Path

import plotly.express as px
import streamlit as st

from analysis import parse, profile

st.set_page_config(page_title="DataLens", layout="wide")
st.sidebar.title("Data source")
upload = st.sidebar.file_uploader("Choose a CSV · 20 MB max", type="csv")
st.title("DataLens")
if upload is None:
    st.caption("DEMO  /  Retail sales in Bangladesh · Upload a CSV to replace this sample.")
    df = parse(Path(__file__).with_name("demo.csv").read_bytes())
else:
    options = {"Comma": ",", "Semicolon": ";", "Tab": "\t", "Pipe": "|"}
    sep = st.sidebar.selectbox("Delimiter", list(options))
    encoding = st.sidebar.selectbox("Encoding", ["utf-8-sig", "cp1252", "latin1"])
    try:
        df = parse(upload.getvalue(), options[sep], encoding)
    except (ValueError, UnicodeError) as error:
        st.error(f"Check the delimiter, encoding and file contents. {error}")
        st.stop()
    st.caption(upload.name)
    if len(df.columns) == 1:
        st.info("Only one column detected. Check the delimiter if you expected more.")

report = profile(df)
duplicates = df.duplicated()
metrics = st.columns(4)
for box, label, value in zip(metrics, ["Rows", "Columns", "Empty cells", "Repeated rows"],
                             [*df.shape, report["Missing"].sum(), duplicates.sum()]):
    box.metric(label, f"{value:,}")
worst = report["Missing %"].idxmax()
if report.loc[worst, "Missing"] > 0:
    st.write("Highest missing share", worst, f'{report.loc[worst, "Missing %"]:.2f}%')

explore, quality, preview = st.tabs(["Explore", "Column report", "Rows"])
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
        st.subheader("Pearson correlation")
        selected = st.multiselect("Numeric columns", numeric, default=numeric[:6],
                                  max_selections=12)
        if len(selected) >= 2:
            corr = df[selected].corr()
            st.plotly_chart(px.imshow(corr, zmin=-1, zmax=1, text_auto=".2f",
                                      color_continuous_scale="RdBu_r"))
            st.caption("Blank cells indicate undefined correlations. Each pair uses complete observations.")
with quality:
    st.dataframe(report)
    st.download_button("Download column report", report.to_csv().encode("utf-8-sig"),
                       "column_report.csv", "text/csv")
with preview:
    mode = st.radio("Show", ["All", "With missing values", "Repeated copies"], horizontal=True)
    rows = df if mode == "All" else df[duplicates if mode == "Repeated copies" else df.isna().any(axis=1)]
    st.caption(f"{len(rows):,} matching rows · preview limited to 500")
    st.dataframe(rows.head(500))
