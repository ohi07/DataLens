from io import BytesIO

import pandas as pd


def parse(data, separator=",", encoding="utf-8-sig"):
    if len(data) > 20 * 1024**2:
        raise ValueError("Choose a CSV up to 20 MB.")
    frame = pd.read_csv(BytesIO(data), sep=separator, encoding=encoding,
                        keep_default_na=False, na_values=[""], low_memory=False)
    if frame.empty:
        raise ValueError("Include a header and at least one data row.")
    return frame


def profile(frame):
    numbers = frame.select_dtypes(include="number")
    result = pd.DataFrame({
        "Type": frame.dtypes.astype(str),
        "Missing": frame.isna().sum(),
        "Missing %": (frame.isna().mean() * 100).round(2),
        "Distinct": frame.nunique(),
    })
    if not numbers.empty:
        result = result.join(numbers.describe().T[["min", "mean", "50%", "max"]])
    return result.rename_axis("Column")


def workbook(data):
    from zipfile import ZipFile

    with ZipFile(BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > 50 * 1024**2:
            raise ValueError("Workbook exceeds 50 MB uncompressed.")
    return pd.ExcelFile(BytesIO(data), engine="openpyxl")


def read_sheet(book, sheet):
    frame = book.parse(sheet, keep_default_na=False, na_values=[""])
    if frame.empty:
        raise ValueError("Choose a sheet containing headers and data.")
    frame.columns = frame.columns.astype(str)
    if frame.columns.has_duplicates:
        raise ValueError("Please give each Excel column a unique name.")
    return frame


def clean(frame, missing, deduplicate):
    result = frame.copy()
    if missing == "Drop incomplete rows":
        result = result.dropna()
    elif missing == "Fill numeric medians":
        for name, col in result.select_dtypes(include="number").items():
            if col.notna().any():
                result[name] = col.fillna(col.median())
    return result.drop_duplicates() if deduplicate else result


def outliers(frame):
    values = frame.select_dtypes(include="number")
    low, high = values.quantile(.25), values.quantile(.75)
    spread = 1.5 * (high - low)
    return values.lt(low - spread) | values.gt(high + spread)


def export_csv(frame, *, include_index=False):
    """Escape spreadsheet control prefixes on textual cells and headers only."""
    def protect(value):
        if isinstance(value, str) and (
            value.startswith(("\t", "\r", "\n"))
            or value.lstrip().startswith(("=", "+", "-", "@"))
        ):
            return "'" + value
        return value

    output = frame.reset_index() if include_index else frame.copy()
    output.columns = [protect(name) for name in output.columns]
    for position in range(len(output.columns)):
        series = output.iloc[:, position]
        if not pd.api.types.is_numeric_dtype(series):
            output.isetitem(position, series.map(protect))
    return output.to_csv(index=False).encode("utf-8-sig")
