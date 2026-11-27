# data/

Datasets used for analysis or by the app: partner datasets, API response samples, CSV/JSON files.

- **Committed:** small, shareable files (roughly under 5 MB), such as `sample-eevo-response.json` or `companies.csv`.
- **Not committed (gitignored):**
  - `data/raw/`: large downloads
  - `data/private/`: anything confidential or not cleared for a public repo
  - `data/cache/`: API response caches
- Add a line below for each dataset saying where it came from, so the data can be traced and reproduced.
- Code reads files from here with paths relative to the repo root, e.g. `Path("data/companies.csv")`.

## Dataset log
| File | Source | Notes |
|---|---|---|
