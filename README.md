# U.S. State Syphilis and Chlamydia Surveillance Panel, 2000–2024

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24721064.svg)](https://doi.org/10.5281/zenodo.24721064)

A tidy, documented panel of reported syphilis and chlamydia cases for the United States, the 50 states, the District of Columbia and seven territories, by year, sex and age group, with matching Census population denominators and rates.

All inputs are public U.S. government data: case counts from CDC's NCHHSTP AtlasPlus and population estimates from the U.S. Census Bureau. Every raw file is included unchanged, with its source address, download date and SHA-256 fingerprint, and every step from download to final table is a short script that anyone can rerun.

**Author:** Maruf Lawal, Independent Researcher (ORCID [0000-0002-8879-0267](https://orcid.org/0000-0002-8879-0267)), maruflawal07@gmail.com

## What is in the panel

| | |
|---|---|
| Geographies | United States; 50 states and DC; 7 territories and freely associated states (as published by CDC) |
| Years | 2000–2024. State rows run through 2023: CDC had not released state-level 2024 data in AtlasPlus at the time of download. National 2024 values are CDC provisional figures. |
| Infections | Chlamydia; primary and secondary syphilis; early non-primary, non-secondary syphilis; unknown-duration or late syphilis (states from 2018); congenital syphilis; plus two derived totals (early syphilis, total syphilis) |
| Breakdowns | Sex (both, male, female) and 12 age groups (all ages, 0–14, 15–19, 20–24, 25–29, 30–34, 35–39, 40–44, 45–54, 55–64, 65+, unknown) |
| Values | Reported cases; CDC's published rate and denominator; an independent Census population and rate per 100,000 from one consistent Census series |
| Size | 262,958 rows in the main (long) table |

Headline national figures for 2024 (CDC provisional): 1,515,985 chlamydia cases, 190,242 syphilis cases of all stages (including 3,941 cases of congenital syphilis, 109.6 per 100,000 live births). 

## Files

| File | What it is |
|---|---|
| `data/processed/sti_state_panel.csv` | Main panel, long format: one row per geography × year × infection × sex × age group |
| `data/processed/sti_state_panel_totals_wide.csv` | One row per geography × year (both sexes, all ages), one column per infection |
| `data/processed/census_population_by_state_sex_age.csv` | The Census denominators used for the rates |
| `data/processed/qa_report.txt` | Quality checks, in plain text. Read this first. |
| `data/processed/qa_*.csv`, `qa_stats.json` | The same checks in machine-readable form |
| `data/raw/` | Every downloaded file, unchanged, plus `PROVENANCE.txt` (one line per file: date, name, size, SHA-256, source, request) |
| `figures/` | National trends and state-by-year rate maps for P&S syphilis and chlamydia |
| `docs/CODEBOOK.md` | Definition of every column |
| `docs/DATA_NOTES.md` | Where each source came from and how it was downloaded |
| `docs/LIMITATIONS.md` | What the data can and cannot tell you |
| `docs/GLOSSARY.md` | Plain-language definitions of terms |

## Quality checks

All automated checks pass (`data/processed/qa_report.txt`):

- the 50 states and DC sum exactly to the national total in every infection-year;
- age groups sum exactly to the all-ages total in every cell;
- a Census population is found for every state, year, sex and age row;
- CDC's and the Census Bureau's state population totals agree within 5% in every state-year (median difference −0.14%);
- 21 of 22 named values match CDC's published surveillance tables exactly. The remaining one (Florida, total syphilis, 2023) differs by one case, a late correction in AtlasPlus.

## How to rebuild it

Requires Python 3.10 or later.

```bash
pip install -r requirements.txt
./run_all.sh
```

This downloads every input again, rebuilds the panel, reruns the checks and redraws the figures. AtlasPlus is revised after each annual report, so a later download may differ slightly from this release; compare fingerprints in `data/raw/PROVENANCE.txt`.

| Script | Step |
|---|---|
| `code/01_fetch.py` | Download CDC AtlasPlus and Census files and log their provenance |
| `code/02_build.py` | Build the panel tables |
| `code/03_qa.py` | Run the quality checks |
| `code/04_figures.py` | Draw the figures |

## Forecast benchmark

The `benchmark/` folder holds a separate, separately cited release built on this panel: an open benchmark for forecasts of reported syphilis and chlamydia cases in U.S. states, with scored forecasts from five standard reference methods and a script to score new forecasts (https://doi.org/10.5281/zenodo.24755670). See `benchmark/README.md`.

## How to cite

Please cite the archived release:

> Lawal, M. (2026). *U.S. State Syphilis and Chlamydia Surveillance Panel, 2000–2024* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24721064

A machine-readable citation is in `CITATION.cff`.

Please also credit the original sources: Centers for Disease Control and Prevention, NCHHSTP AtlasPlus; and U.S. Census Bureau, Population Estimates Program.

## Licence

Processed data and figures: CC BY 4.0. Code: MIT. Raw inputs are U.S. government works in the public domain. See `LICENSE` and `LICENSE-DATA.md`.
