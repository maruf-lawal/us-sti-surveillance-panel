# U.S. State Syphilis and Chlamydia Surveillance Panel, 2000–2024

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24721063.svg)](https://doi.org/10.5281/zenodo.24721063)

This DOI always points to the latest version. Version 1.1.0: https://doi.org/10.5281/zenodo.25342115 · Version 1.0.0: https://doi.org/10.5281/zenodo.24721064

A tidy, documented panel of reported syphilis and chlamydia cases for the United States, the 50 states, the District of Columbia, five U.S. territories and two freely associated states, by year, sex and age group, with matching Census population denominators and rates.

All inputs are public U.S. government data: case counts from CDC's NCHHSTP AtlasPlus and population estimates from the U.S. Census Bureau. Every raw file is included unchanged, with its source address, download date and SHA-256 fingerprint, and every step from download to final table is a short script that anyone can rerun.

**Author:** Maruf Lawal, Independent Researcher (ORCID [0000-0002-8879-0267](https://orcid.org/0000-0002-8879-0267)), maruflawal07@gmail.com

## What is in the panel

| | |
|---|---|
| Geographies | United States; 50 states and DC; 7 territories and freely associated states (as published by CDC; Marshall Islands and Palau have no counts) |
| Years | 2000–2024. State counts run through 2023: state-level 2024 data were not in AtlasPlus at the time of download (state rows for 2024 are present but blank). National 2024 values are CDC provisional figures. |
| Infections | Chlamydia; primary and secondary syphilis; early non-primary, non-secondary syphilis; unknown-duration or late syphilis (states from 2018); congenital syphilis; plus two derived totals (early syphilis, total syphilis) |
| Breakdowns | Sex (both, male, female) and 12 age groups (all ages, 0–14, 15–19, 20–24, 25–29, 30–34, 35–39, 40–44, 45–54, 55–64, 65+, unknown) |
| Values | Reported cases; CDC's rate and denominator (with `rate_source` saying whether the rate is CDC's or calculated); an independent Census population and rate per 100,000 from one consistent Census series |
| Size | 262,958 rows in the main (long) table |

Headline national figures for 2024 (CDC provisional): 1,515,985 chlamydia cases, 190,242 syphilis cases of all stages (including 3,941 cases of congenital syphilis, 109.6 per 100,000 live births). 

## What changed in version 1.1.0

- **Maryland 2021.** CDC flags Maryland's 2021 cells as "Data suppressed" (after a network security incident, the Maryland Department of Health could not complete its 2021 STI reporting) but AtlasPlus still returns counts for them. These 145 counts are now kept in a new column, `cases_as_returned`, and left blank in `cases`; derived early and total syphilis for Maryland 2021 are blank too. In version 1.0.0 they were in `cases`.
- **`rate_source`** says whether `cdc_rate` is CDC's published rate or, for derived early and total syphilis, a rate calculated from the summed count and CDC's P&S denominator.
- **Clearer labels** for derived rows that could not be computed, and a `suppressed_by_cdc` column in the wide table.
- **Stricter quality checks:** exact agreement required for state-to-national sums and for age sums, now covering every indicator with age groups. Results are unchanged.
- **Exact software versions** in `requirements.txt`, and `run_all.sh` now rebuilds from the archived raw files by default.

Apart from these, every count, rate and population is identical to version 1.0.0. See `CHANGELOG.md`.

## Files

| File | What it is |
|---|---|
| `data/processed/sti_state_panel.csv` | Main panel, long format: one row per geography × year × infection × sex × age group |
| `data/processed/sti_state_panel_totals_wide.csv` | One row per geography × year (both sexes, all ages), one column per infection, plus which indicators CDC suppressed |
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

- the 50 states and DC sum exactly to the national total in all 132 indicator-years where every jurisdiction has a count (using counts as returned by CDC, whose national totals include Maryland 2021);
- the ten age groups plus unknown age sum exactly to the all-ages total in all 15,438 complete sets (state × year × sex, for every indicator with age groups);
- a Census population is found for every eligible state row (all except congenital syphilis and unknown age);
- CDC's and the Census Bureau's state population totals (all ages, both sexes) agree within 5% in every state-year (median difference −0.14%, largest 4.34%);
- of 23 selected values compared with CDC's published surveillance tables (2022, 2023 and provisional 2024 reports), 21 match exactly. The two others are linked: Florida's 2023 congenital syphilis count is 236 in AtlasPlus and 235 in the 2023 report, which accounts for its one-case difference in total syphilis (18,800 vs 18,799). CDC's later 2024 report also revised the 2023 national congenital total, so this is consistent with a later revision. The panel keeps the value as served.

The report also lists, without changing them, state-years with a high share of cases of unknown age and large one-year changes; the screening rules are given there.

## How to rebuild it

Built with Python 3.13 and the exact package versions in `requirements.txt`.

```bash
pip install -r requirements.txt
./run_all.sh
```

This rebuilds the panel from the archived raw files in `data/raw/`, reruns the checks and redraws the figures. With the listed versions it reproduces every file in `data/processed/` exactly; in tests with other versions the data files were the same and only the figure images rendered differently. `./run_all.sh --download` downloads every input again first; AtlasPlus is revised after each annual report, so a fresh download may differ slightly from this release (compare fingerprints in `data/raw/PROVENANCE.txt`).

| Script | Step |
|---|---|
| `code/01_fetch.py` | Download CDC AtlasPlus and Census files and log their provenance (only with `--download`) |
| `code/02_build.py` | Build the panel tables |
| `code/03_qa.py` | Run the quality checks |
| `code/04_figures.py` | Draw the figures |

## Forecast benchmark

The `benchmark/` folder holds a separate, separately cited release built on this panel: an open benchmark for forecasts of reported syphilis and chlamydia cases in U.S. states, with scored forecasts from six simple reference methods and a script to score new forecasts (https://doi.org/10.5281/zenodo.24755669, all versions). See `benchmark/README.md`.

## Manuscript reproduction

The `manuscript/` folder regenerates every number, table and figure in the paper describing the panel and benchmark (`python manuscript/reproduce_all.py`; see `manuscript/README.md`).

## How to cite

Please cite the archived release:

> Lawal, M. (2026). *U.S. State Syphilis and Chlamydia Surveillance Panel, 2000–2024* (Version 1.1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25342115

A machine-readable citation is in `CITATION.cff`.

Please also credit the original sources: Centers for Disease Control and Prevention, NCHHSTP AtlasPlus; and U.S. Census Bureau, Population Estimates Program.

## Licence

Processed data and figures: CC BY 4.0. Code: MIT. The raw CDC and Census inputs are U.S. government works and keep their source terms (public domain). See `LICENSE` and `LICENSE-DATA.md`.
