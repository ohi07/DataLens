# Contributing to DataLens

Start with the [local setup](README.md#getting-started). Keep each pull request focused on one change. Include the expected behavior, a short way to reproduce it and the tests you ran. For visual changes, include desktop and mobile screenshots using [demo.csv](demo.csv).

Use fictional data. Keep customer spreadsheets, personal details, credentials and deployment tokens out of issues, screenshots and commits.

## Browser checks

After `npm ci`, run the unit tests and build the production site.

```sh
npm test
npm run build
```

For browser tests, activate a Python virtual environment and run the following commands. The script serves the built files on a temporary local port and checks desktop and mobile widths.

```sh
python -m pip install playwright openpyxl
python -m playwright install chromium
python smoke.py
```

To test the single-file version, run `npm run standalone` followed by `python smoke.py`. Both builds replace `dist`.

## Python checks

With the Python environment active and dependencies installed from [requirements.txt](requirements.txt), run `python -m unittest -v`. Include a small regression test when fixing parsing, cleaning, chart or report behavior.
