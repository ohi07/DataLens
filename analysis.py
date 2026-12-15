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
