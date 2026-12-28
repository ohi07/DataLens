# Reading DataLens results

[Open the demo](https://datalens-opal.vercel.app) · [Back to the README](../README.md)

## Before importing

Use a single header row with unique, nonempty names. The browser detects comma, tab, pipe and semicolon delimiters. CSV text must be UTF-8. Blank or whitespace-only fields count as missing. Literal `NA` is text.

The browser accepts up to 20 MiB per file, 200 columns and one million data cells per parsed sheet. Parsing can briefly pause the tab. Open only trusted workbooks. Compressed XLSX files can expand substantially, and formula results depend on values cached by the spreadsheet editor. Recalculate and save the workbook if results look stale.

## Filters and duplicate rows

Search looks across columns and ignores letter case. Exact value matching uses the selected column and respects case. Hiding incomplete rows removes records with any blank field. Removing duplicates keeps the first occurrence of each complete row pattern, including any blank fields.

The browser previews the first 100 matching rows. CSV export includes every matching row. Reloading the page clears the session. Use **Load demo data** to replace the current file with the sample.

## Distribution and outliers

Text fields show up to eight common values in the browser. Numeric fields use up to eight equal-width bins. Each interval includes its lower end, and the last interval also includes the maximum.

The interquartile range (IQR) is the distance between the 25th and 75th percentiles. Values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR receive a flag. A row may have multiple flagged cells. A flagged value can be valid, so check the source before excluding it.

## Correlation and regression

The browser heatmap uses the first eight numeric columns and first 5,000 visible rows. Each cell uses the rows where both values are present. A dash means there are fewer than three complete pairs or a field has no variation.

The scatter plot uses the first 5,000 complete pairs after filtering. Its sample can differ from the heatmap when there are missing values. The fitted line uses ordinary least squares with one predictor. Pearson r describes linear association. R² measures fit on the displayed sample. Neither proves causation or predicts performance on new data.

K-means standardizes both axes before grouping points. Choose two to four clusters. Counts follow teal, orange, purple and pink. Row order, outliers and the number of distinct pairs can change the result.

## Exports

Browser CSV export adds an apostrophe before formula-like values, including negative numbers. Check numeric types before reusing the exported file. Import untrusted CSVs as text in spreadsheet software. The browser print report omits the raw preview, but labels, filenames and category values can still identify people or organizations.

## Python edition

Pandas infers column types, so identifiers with leading zeros may change. Duplicates are compared after parsing. Workbooks have a 50 MiB expanded archive limit.

Cleaning happens before deduplication. Median filling leaves entirely missing columns unchanged. Select **Keep** and uncheck **Remove repeated rows** to restore the original view. The column report labels the median as **50%**.

Category charts show up to 15 values. The heatmap supports up to 12 numeric columns. Line and scatter charts follow file order for up to 5,000 complete pairs. Grouped means show the top 20 groups. The PDF uses Helvetica and may shorten labels or omit non-Latin characters. Use the UTF-8 column report CSV for full labels.
