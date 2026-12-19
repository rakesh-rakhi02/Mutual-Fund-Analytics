# Mutual Fund Analytics

## 1. Project Overview
This project ingests historical mutual fund industry datasets, fetches live daily Net Asset Value (NAV) histories for six major Indian Large Cap (Direct Plan – Growth) mutual funds from [MFAPI](https://api.mfapi.in/), and validates all datasets for structural integrity and data quality using Python and Pandas.

Raw CSV datasets and sensitive ingestion logs are excluded from version control via `.gitignore`.

## 2. Objectives
- Ingest and inspect 10 core mutual fund industry CSV datasets (87,533 total records).
- Integrate with `api.mfapi.in` to fetch live, verified historical NAV data for HDFC, SBI, ICICI Prudential, Nippon India, Axis, and Kotak Large Cap Direct–Growth schemes.
- Guard against incorrect scheme codes through automated fund house and scheme name identity validation.
- Perform repeatable data quality checks (missing values, duplicates, valid dates, positive numeric NAVs) and document findings and upstream anomalies.

## 3. Technologies Used
- **Language:** Python 3
- **Data Processing:** `pandas`, `numpy`
- **API Integration:** `requests` (MFAPI REST API)
- **Visualization & Notebooks (installed for downstream analysis):** `matplotlib`, `seaborn`, `plotly`, `jupyter`, `notebook`, `jupyterlab`
- **Database / Stats (installed for downstream analysis):** `SQLAlchemy`, `scipy`
- **Version Control:** Git & GitHub

See [`requirements.txt`](requirements.txt) for exact pinned versions.

## 4. Dataset Descriptions

### Core Industry Datasets (10 CSVs in `data/raw/`)
Inspected in [`reports/data_quality_summary.md`](reports/data_quality_summary.md) (87,533 rows, 81 columns):

| Dataset | Rows | Columns |
|---|---:|---:|
| Investor Transactions | 32,778 | 13 |
| Portfolio Holdings | 322 | 8 |
| Benchmark Indices | 8,050 | 3 |
| Fund Master | 40 | 15 |
| NAV History | 46,000 | 3 |
| AUM by Fund House | 90 | 5 |
| Monthly SIP Inflows | 48 | 6 |
| Category Inflows | 144 | 3 |
| Industry Folio Count | 21 | 6 |
| Scheme Performance | 40 | 19 |

### Live MFAPI NAV Datasets (6 CSVs in `data/raw/`)
Schema for each file: `date,nav,scheme_code,scheme_name,fund_house`.

| Output File | Scheme Code | Exact Scheme Name | Rows | Date Range |
|---|---:|---|---:|---|
| `hdfc_top100_nav.csv` | `119018` | HDFC Large Cap Fund - Direct Plan - Growth Option | 3,437 | 2013-01-01 to 2026-12-18 |
| `sbi_large_cap_nav.csv` | `119598` | SBI Large Cap Fund - Direct Plan - Growth | 3,446 | 2013-01-02 to 2026-12-18 |
| `icici_large_cap_nav.csv` | `120586` | ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | 3,436 | 2013-01-02 to 2026-12-18 |
| `nippon_large_cap_nav.csv` | `118632` | Nippon India Large Cap Fund - Direct Plan - Growth Option | 3,436 | 2013-01-02 to 2026-12-18 |
| `axis_large_cap_nav.csv` | `120465` | Axis Large Cap Fund - Direct Plan - Growth Option | 3,444 | 2013-01-02 to 2026-12-18 |
| `kotak_large_cap_nav.csv` | `120152` | Kotak Large Cap Fund - Direct Plan - Growth | 3,435 | 2013-01-02 to 2026-12-18 |

## 5. Data Ingestion Process
[`data_ingestion.py`](data_ingestion.py) scans `data/raw/` for CSV files, loads each into a Pandas DataFrame, and reports:
- Shape and column data types
- Sample first 5 rows
- Missing values per column
- Duplicate row count
- Completely empty columns

Findings from the initial 10-dataset inspection are documented in [`reports/data_quality_summary.md`](reports/data_quality_summary.md). Note that once the 6 live NAV CSVs are added to `data/raw/`, `data_ingestion.py` will report a warning because more than 10 CSV files are present.

## 6. MFAPI Integration
Live NAV data is retrieved from the public MFAPI endpoint:
- **Scheme NAV endpoint:** `GET https://api.mfapi.in/mf/{scheme_code}`
- **Scheme search endpoint:** `GET https://api.mfapi.in/mf/search?q={query}`

Each scheme code was verified against the live `meta` payload (`fund_house`, `scheme_name`, `scheme_code`) because several originally supplied codes pointed to different funds (including `125497`, which resolves to SBI Small Cap Fund instead of HDFC Top 100 / Large Cap). Supporting diagnostic scripts:
- [`check_scheme_codes.py`](check_scheme_codes.py) – verifies what MFAPI returns for a map of scheme codes.
- [`search_correct_codes.py`](search_correct_codes.py) – searches MFAPI for current scheme names (output saved in [`scheme_search_results.txt`](scheme_search_results.txt)).

## 7. NAV-Fetching Process
- **[`live_nav_fetch.py`](live_nav_fetch.py):** Fetches HDFC Large Cap Direct–Growth (`119018`), validates fund house and scheme identity, parses dates (`%d-%m-%Y`) and numeric NAVs, checks data quality, and writes `data/raw/hdfc_top100_nav.csv`.
- **[`fetch_multiple_nav.py`](fetch_multiple_nav.py):** Fetches all 6 verified Large Cap Direct–Growth schemes with rate limiting (`time.sleep(1)`), validates fund house and scheme identity (requiring `LARGE CAP`, `DIRECT`, and `GROWTH` while excluding `LARGE & MID`), logs and removes invalid non-positive NAV records (such as Axis Large Cap's `2013-04-07` Sunday `0.0` upstream artifact), and saves each CSV to `data/raw/`.

## 8. Data Validation
- **[`final_nav_verification.py`](final_nav_verification.py):** Runs structural and quality checks on all 6 NAV CSVs:
  - File existence and required columns (`date`, `nav`, `scheme_code`, `scheme_name`, `fund_house`)
  - Record availability and exact `scheme_code` match
  - Zero missing values, zero duplicate rows, zero duplicate dates
  - Valid parsed dates and strictly positive NAV values
- **[`validate_nav_data.py`](validate_nav_data.py):** Supplemental inspection script summarizing columns, missing/invalid values, duplicates, date ranges, and sample rows.
- Full results and discrepancy notes are documented in [`reports/nav_data_validation.md`](reports/nav_data_validation.md).

## 9. How to Run the Project

### Prerequisites
- Python 3.x
- Internet access for fetching live NAV data from `api.mfapi.in`

### Setup
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Run Scripts
```powershell
# 1. Inspect CSV datasets in data/raw/
python data_ingestion.py

# 2. Fetch HDFC Large Cap (119018) live NAV
python live_nav_fetch.py

# 3. Fetch all 6 verified Large Cap Direct-Growth NAV datasets
python fetch_multiple_nav.py

# 4. Run final structural and data-quality validation
python final_nav_verification.py
```

## Project Structure
```text
Mutual Fund Analytics/
├── data/
│   ├── raw/                        # Raw CSVs (git-ignored)
│   └── processed/                  # Processed datasets
├── notebooks/                      # Jupyter notebooks
├── sql/                            # SQL scripts
├── dashboard/                      # Dashboard assets
├── reports/
│   ├── data_quality_summary.md
│   └── nav_data_validation.md
├── data_ingestion.py
├── live_nav_fetch.py
├── fetch_multiple_nav.py
├── final_nav_verification.py
├── validate_nav_data.py
├── check_scheme_codes.py
├── search_correct_codes.py
├── scheme_check.txt
├── scheme_search_results.txt
├── requirements.txt
├── .gitignore
└── README.md
```

