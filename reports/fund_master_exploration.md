# Mutual Fund Analytics – Fund Master Exploration Report

**Dataset:** `data/raw/1788499983024-b042c300-01_fund_master.csv` *(read-only; unmodified)*  
**Script:** `notebooks/01_fund_master_exploration.py`  
**Generated:** 2026-12-20

---

## 1. Dataset Shape, Columns & Data Types
- **Shape:** `40 rows × 15 columns`
- **Columns & Data Types:**

| Column | Data Type | Note |
|---|---|---|
| `amfi_code` | `int64` | Unique numeric scheme identifier (primary key) |
| `fund_house` | `str` | AMC name |
| `scheme_name` | `str` | Scheme, plan, and option label |
| `category` | `str` | Asset class (`Equity` / `Debt`) |
| `sub_category` | `str` | Fund sub-category |
| `plan` | `str` | `Regular` (32) or `Direct` (8) |
| `launch_date` | `str` | Stored as string — parse to `datetime` in preprocessing |
| `benchmark` | `str` | Benchmark index name |
| `expense_ratio_pct` | `float64` | Expense ratio (%) |
| `exit_load_pct` | `float64` | Exit load (%) |
| `min_sip_amount` | `int64` | Minimum SIP amount (INR) |
| `min_lumpsum_amount` | `int64` | Minimum lump-sum amount (INR) |
| `fund_manager` | `str` | Fund manager name |
| `risk_category` | `str` | Riskometer-style category |
| `sebi_category_code` | `str` | Structured SEBI-style category code |

## 2–5. Unique Values Summary
- **Unique Fund Houses (10):** Aditya Birla Sun Life MF, Axis Mutual Fund, DSP Mutual Fund, HDFC Mutual Fund, ICICI Prudential MF, Kotak Mahindra MF, Mirae Asset MF, Nippon India MF, SBI Mutual Fund, UTI Mutual Fund
- **Unique Categories (2):** Debt, Equity
- **Unique Sub-Categories (12):** ELSS, Flexi Cap, Gilt, Index, Index/ETF, Large & Mid Cap, Large Cap, Liquid, Mid Cap, Short Duration, Small Cap, Value
- **Unique Risk Categories (5):** High, Low, Moderate, Moderately High, Very High

## 6. Schemes per Fund House
| Fund House | Schemes |
|---|---:|
| SBI Mutual Fund | 5 |
| HDFC Mutual Fund | 5 |
| ICICI Prudential MF | 5 |
| Nippon India MF | 5 |
| Kotak Mahindra MF | 4 |
| Axis Mutual Fund | 4 |
| Aditya Birla Sun Life MF | 3 |
| UTI Mutual Fund | 3 |
| Mirae Asset MF | 3 |
| DSP Mutual Fund | 3 |
| **Total** | **40** |

## 7. Schemes per Category
| Category | Schemes | Share (%) |
|---|---:|---:|
| Equity | 34 | 85.0% |
| Debt | 6 | 15.0% |

## 8. Schemes per Sub-Category
| Sub-Category | Schemes |
|---|---:|
| Large Cap | 14 |
| Mid Cap | 7 |
| Small Cap | 6 |
| Liquid | 3 |
| Gilt | 2 |
| Flexi Cap | 2 |
| Short Duration | 1 |
| Value | 1 |
| Index/ETF | 1 |
| Index | 1 |
| Large & Mid Cap | 1 |
| ELSS | 1 |

## 9. Risk Category Distribution
| Risk Category | Schemes | Share (%) |
|---|---:|---:|
| Moderate | 16 | 40.0% |
| High | 8 | 20.0% |
| Very High | 6 | 15.0% |
| Low | 6 | 15.0% |
| Moderately High | 4 | 10.0% |

## 10. AMFI Scheme Codes, Scheme Names & Fund Houses
| AMFI Code | Scheme Name | Fund House |
|---:|---|---|
| `119551` | SBI Bluechip Fund - Regular Plan - Growth | SBI Mutual Fund |
| `119552` | SBI Bluechip Fund - Direct Plan - Growth | SBI Mutual Fund |
| `119598` | SBI Small Cap Fund - Regular Plan - Growth | SBI Mutual Fund |
| `119599` | SBI Small Cap Fund - Direct Plan - Growth | SBI Mutual Fund |
| `119120` | SBI Magnum Gilt Fund - Regular Plan - Growth | SBI Mutual Fund |
| `100016` | HDFC Top 100 Fund - Regular Plan - Growth | HDFC Mutual Fund |
| `125497` | HDFC Top 100 Fund - Direct Plan - Growth | HDFC Mutual Fund |
| `100033` | HDFC Mid-Cap Opportunities Fund - Regular - Growth | HDFC Mutual Fund |
| `125498` | HDFC Mid-Cap Opportunities Fund - Direct - Growth | HDFC Mutual Fund |
| `100025` | HDFC Short Term Debt Fund - Regular - Growth | HDFC Mutual Fund |
| `120503` | ICICI Pru Bluechip Fund - Regular - Growth | ICICI Prudential MF |
| `120504` | ICICI Pru Bluechip Fund - Direct - Growth | ICICI Prudential MF |
| `120505` | ICICI Pru Midcap Fund - Regular - Growth | ICICI Prudential MF |
| `120506` | ICICI Pru Value Discovery Fund - Regular - Growth | ICICI Prudential MF |
| `120507` | ICICI Pru Liquid Fund - Regular - Growth | ICICI Prudential MF |
| `118632` | Nippon India Large Cap Fund - Regular - Growth | Nippon India MF |
| `118633` | Nippon India Large Cap Fund - Direct - Growth | Nippon India MF |
| `118634` | Nippon India Small Cap Fund - Regular - Growth | Nippon India MF |
| `118635` | Nippon India ETF Nifty 50 BeES | Nippon India MF |
| `118636` | Nippon India Gilt Securities Fund - Regular - Growth | Nippon India MF |
| `120841` | Kotak Bluechip Fund - Regular - Growth | Kotak Mahindra MF |
| `120842` | Kotak Emerging Equity Fund - Regular - Growth | Kotak Mahindra MF |
| `120843` | Kotak Flexicap Fund - Regular - Growth | Kotak Mahindra MF |
| `120844` | Kotak Liquid Fund - Regular - Growth | Kotak Mahindra MF |
| `119092` | Axis Bluechip Fund - Regular - Growth | Axis Mutual Fund |
| `119093` | Axis Bluechip Fund - Direct - Growth | Axis Mutual Fund |
| `119094` | Axis Midcap Fund - Regular - Growth | Axis Mutual Fund |
| `119095` | Axis Small Cap Fund - Regular - Growth | Axis Mutual Fund |
| `101206` | ABSL Frontline Equity Fund - Regular - Growth | Aditya Birla Sun Life MF |
| `101207` | ABSL Small Cap Fund - Regular - Growth | Aditya Birla Sun Life MF |
| `101208` | ABSL Liquid Fund - Regular - Growth | Aditya Birla Sun Life MF |
| `102885` | UTI Nifty 50 Index Fund - Regular - Growth | UTI Mutual Fund |
| `102886` | UTI Mid Cap Fund - Regular - Growth | UTI Mutual Fund |
| `102887` | UTI Flexi Cap Fund - Regular - Growth | UTI Mutual Fund |
| `148567` | Mirae Asset Large Cap Fund - Regular - Growth | Mirae Asset MF |
| `148568` | Mirae Asset Emerging Bluechip Fund - Regular - Growth | Mirae Asset MF |
| `148569` | Mirae Asset Tax Saver Fund - Regular - Growth | Mirae Asset MF |
| `149322` | DSP Top 100 Equity Fund - Regular - Growth | DSP Mutual Fund |
| `149323` | DSP Midcap Fund - Regular - Growth | DSP Mutual Fund |
| `149324` | DSP Small Cap Fund - Regular - Growth | DSP Mutual Fund |

## 11. Duplicate AMFI Codes
- **Duplicate rows on `amfi_code`:** `0`
- **Unique `amfi_code` values:** `40 / 40` (clean primary key within this table)

## 12. Missing Values
- **Total missing values:** `0` across all 15 columns.

## 13. Relationship Between AMFI Codes & Scheme Metadata
AMFI codes do **not** encode category, sub-category, plan, or risk:
- **Overlapping numeric ranges across categories:** Debt (`100025`–`120844`) overlaps completely inside Equity (`100016`–`149324`).
- **Overlapping ranges across risk categories:** `Low` (`100025`–`120844`), `Moderate` (`100016`–`149322`), `High` (`100033`–`149323`), `Moderately High` (`102887`–`148568`), `Very High` (`101207`–`149324`).
- **Overlapping ranges across plans:** `Regular` (`100016`–`149324`, 32 schemes) and `Direct` (`118633`–`125498`, 8 schemes).
- **Critical Synthetic/Placeholder Clustering Discovery:** 8 of the 10 fund houses have strictly consecutive (`+1`) AMFI code blocks inside `fund_master.csv`:
  - Aditya Birla Sun Life MF: `101206`–`101208` (`diffs=[1, 1]`)
  - UTI Mutual Fund: `102885`–`102887` (`diffs=[1, 1]`)
  - Nippon India MF: `118632`–`118636` (`diffs=[1, 1, 1, 1]`)
  - Axis Mutual Fund: `119092`–`119095` (`diffs=[1, 1, 1]`)
  - ICICI Prudential MF: `120503`–`120507` (`diffs=[1, 1, 1, 1]`)
  - Kotak Mahindra MF: `120841`–`120844` (`diffs=[1, 1, 1]`)
  - Mirae Asset MF: `148567`–`148569` (`diffs=[1, 1]`)
  - DSP Mutual Fund: `149322`–`149324` (`diffs=[1, 1]`)
  - HDFC spans `100016`–`125498` (`span=25,482`), and SBI spans `119120`–`119599` (`span=479`) with paired `+1` increments.
- **Root cause of assignment MFAPI mismatches:** This table is the source of the erroneous scheme codes (`125497`, `119551`, `120503`, `119092`, `120841`) used in the assignment prompt! Even `118632` is labeled `Regular` here, whereas live MFAPI `118632` is `Direct Plan - Growth Option`.

### SEBI Category Code Mapping in Dataset
| SEBI Code | Category | Sub-Category | Risk Category | Schemes |
|---|---|---|---|---:|
| `DC01` | Debt | Liquid | Low | 3 |
| `DC02` | Debt | Gilt | Low | 2 |
| `DC02` | Debt | Short Duration | Low | 1 |
| `EC01` | Equity | Large Cap | Moderate | 14 |
| `EC02` | Equity | Mid Cap | High | 7 |
| `EC03` | Equity | Small Cap | Very High | 6 |
| `EC04` | Equity | Flexi Cap | Moderately High | 2 |
| `EC04` | Equity | Large & Mid Cap | Moderately High | 1 |
| `EC05` | Equity | ELSS | High | 1 |
| `EC06` | Equity | Value | Moderately High | 1 |
| `EI01` | Equity | Index | Moderate | 1 |
| `EI01` | Equity | Index/ETF | Moderate | 1 |

*(Note: `DC02`, `EC04`, and `EI01` are shared across multiple sub-categories within this dataset.)*

## 14. Difference Between AMFI Scheme Codes & SEBI Category Codes
| Aspect | AMFI Scheme Code (`amfi_code`) | SEBI Category Code (`sebi_category_code`) |
|---|---|---|
| **Purpose** | Unique numeric primary key / API lookup ID for one exact scheme, plan, and option | Structured regulatory classification code grouping similar funds |
| **Cardinality** | One unique code per row (`40/40` unique here) | Shared across many funds and AMCs (`9` distinct codes cover `40` schemes) |
| **Semantic Meaning** | **None** — does not reliably encode AMC, category, plan, or risk | **Yes** — prefix indicates asset class/style (`EC`=Equity active, `EI`=Equity index/ETF, `DC`=Debt) and digits group sub-categories |
| **Example** | `119551` vs `119552` (two distinct IDs) | `EC01` (all 14 Large Cap Equity funds across 10 AMCs share `EC01`) |
