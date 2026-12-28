# DataLens

[![Version 0.8](https://img.shields.io/badge/version-0.8-08796f)](CHANGELOG.md)
[![MIT license](https://img.shields.io/badge/license-MIT-264653)](LICENSE)

Explore CSV and Excel files in your browser. Find missing values, check for duplicates, and see how the numbers change when you filter the data. Your spreadsheet stays on your device in the browser edition.

**[Open the live demo](https://datalens-opal.vercel.app)** · [Sample CSV](demo.csv) · [Local setup](#getting-started) · [Analysis guide](docs/analysis.md) · [Privacy review](docs/compliance.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dashboard-dark.png">
  <img src="docs/dashboard-light.png" alt="DataLens showing 10 retail sales records from Bangladesh, with one missing sales value and one duplicate row.">
</picture>

## Try it in a minute

The demo opens with [fictional retail sales from Bangladesh](demo.csv). No account or upload is needed.

1. Select **Remove duplicates**. The row count drops from 10 to 9.
2. Select **Hide incomplete**. Eight rows remain, all with recorded sales.
3. Choose **Units** under **Distribution** to see a histogram. Select **Clear filters** to bring back all 10 rows.
4. Use **Export filtered CSV** to save the visible dataset or **Print / Save PDF** to share a summary without the row preview.

## What can you learn from a spreadsheet?

| Question | Where to look |
| --- | --- |
| Which column has the most gaps? | **Findings** highlights the largest missing share. **Column report** shows counts for every field. |
| How often does each value occur? | **Distribution** shows category counts or a numeric histogram. |
| Which values deserve a closer look? | **IQR flags** counts unusually high or low values without removing them. |
| Which measures move together? | **Correlation heatmap** compares numeric fields. **Relationships** plots a pair with a fitted line and color-coded clusters. |

![Units sold against sales in BDT, with a fitted line and two clusters for the nine complete pairs](docs/relationships.png)

The demo has ten sales records, but only nine have both units and sales recorded. The chart uses those nine pairs. The [analysis guide](docs/analysis.md) explains sampling, outliers, correlation and export limits.

## Choose an edition

| | Browser dashboard | Python dashboard |
| --- | --- | --- |
| Best for | Quick checks, filtering and exploring relationships | Filling numeric gaps and building custom charts |
| Processing | In the browser tab | On the machine running Streamlit |
| Visuals | Histograms, heatmap, regression and k-means | Plotly scatter, line, grouped means and heatmap |
| Exports | Filtered CSV and print-to-PDF | Data CSV, column report CSV and PDF summary |
| Built with | JavaScript, Vite, Papa Parse, read-excel-file, Canvas | Python, Pandas, Streamlit, Plotly, openpyxl, ReportLab |

Both editions read CSV and XLSX. The browser edition accepts UTF-8 data up to 20 MiB, 200 columns and one million data cells. For private files, use the browser edition or run Streamlit locally. A hosted Streamlit server receives uploaded files.

## Getting started

Clone the repository once, then choose either edition. Run the commands from the project root.

```sh
git clone https://github.com/ohi07/DataLens.git
cd DataLens
```

### Browser dashboard

Use Node.js 22.12+ or 24. Open the local URL printed by Vite.

```sh
npm ci
npm run dev
```

For an offline copy, run `npm run standalone` and open `dist/index.html`. This build bundles the scripts and styles into one file.

### Python dashboard

Use Python 3.11. Run the first two commands once. On later visits, run only the final command.

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

**Linux and macOS**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

## Self-hosting

[Deploy your own copy on Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fohi07%2FDataLens)

For an existing fork, import the repository root, keep [vercel.json](vercel.json), and use `npm run build` with output directory `dist`. The static site needs no API keys or database. Pushes to `main` on this repository trigger production builds for the live demo.

For Streamlit Community Cloud, select your repository, branch and [app.py](app.py) as the entry point. Use Python 3.11 and test with the demo before sharing.

## Roadmap

Proposed improvements for future releases include background parsing for larger files, a keyboard-accessible chart inspector and saved filter presets. See the [changelog](CHANGELOG.md) for shipped features.

## Contributing

[Report a bug or suggest an improvement](https://github.com/ohi07/DataLens/issues). For code changes, follow the [testing and contribution guide](CONTRIBUTING.md). Use synthetic examples in public issues and pull requests.

## License

[MIT](LICENSE) · Abdur Rahman Ohi
