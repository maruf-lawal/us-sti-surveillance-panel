# Changelog: U.S. State Syphilis and Chlamydia Surveillance Panel

## 1.1.0 (@@RELEASE_DATE@@)

Same raw files as 1.0.0 (downloaded 1 December 2026; fingerprints unchanged). Changes:

- **Maryland 2021.** CDC flags Maryland's 2021 cells "Data suppressed" (Maryland could not complete its 2021 reporting) but AtlasPlus still returns counts. These counts (145 AtlasPlus cells) are now in a new column, `cases_as_returned`, and blank in `cases`, as are the derived early and total syphilis rows built from them (37 rows). In 1.0.0 they were in `cases`.
- **New column `rate_source`** in the main panel: `CDC` for CDC-published rates, `Calculated (...)` for derived early and total syphilis. In 1.0.0 the calculated rates for derived rows were in `cdc_rate` without a label.
- **Derived-row labels.** Derived rows that cannot be computed are now labelled `Derived: not available (a component is missing)` or `(... suppressed by CDC)` instead of `Not available`.
- **Wide table.** New column `suppressed_by_cdc`; the Maryland 2021 row is kept with blank counts.
- **Quality checks tightened.** States must sum exactly to the national total (was: within 0.5%); age groups must sum exactly in every complete set, now for all five indicators with age groups (was: chlamydia and P&S, at least 95% of cells). Both still pass with no differences. The comparison of Census-based and CDC rates now uses CDC-published rates only. A Florida 2023 congenital syphilis spot check was added (it explains the one-case total syphilis difference). Screening thresholds are stated in the report.
- **Reproducibility.** `requirements.txt` gives exact package versions; `run_all.sh` rebuilds from the archived raw files by default (`--download` to fetch again).
- **Documentation** updated (codebook, data notes, limitations, licence wording).

Every other count, rate and population is identical to 1.0.0.

## 1.0.0 (2026-12-01)

First release.
