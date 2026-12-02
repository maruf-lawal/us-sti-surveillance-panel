# Task rules

These rules are fixed for version 1.0.0 of the benchmark. They are set in code in `benchmark/code/scoring.py`.

## What is forecast

| Item | Rule |
|---|---|
| Quantity | Reported annual cases (both sexes, all ages), as given in the panel's `sti_state_panel_totals_wide.csv` |
| Places | The 50 states and the District of Columbia (FIPS codes as in the panel). National and territory rows are not scored. |
| Infections | `chlamydia`, `ps_syphilis` (primary and secondary), `early_syphilis` (primary, secondary and early non-primary non-secondary), `congenital_syphilis` |
| Origin | The latest year of data a forecast may use |
| Horizons | 1, 2 and 3 years after the origin; `target_year` = `origin_year` + `horizon` |
| Scored target years | 2010–2023 |
| Periods reported | 2010–2019; 2020–2021 (COVID-19 years); 2022–2023 |
| Forecast content | A point forecast and the 23 quantiles 0.01, 0.025, 0.05, 0.10, 0.15, …, 0.90, 0.95, 0.975, 0.99 |

## The data rule

A forecast with origin T may use only reported values for years up to and including T. It may not use any value, summary, choice or setting that depends on later years. The reported values to be compared with forecasts are those in panel version 1.0.0 (https://doi.org/10.5281/zenodo.24721064); later revisions by CDC do not change the scores of this version.

Methods that use other data sources (for example, testing volumes or population data) are welcome, as long as the same rule applies to those sources and they are described.

## Scores

For each forecast:

- **Absolute percentage error** of the point forecast: |point − reported| / reported × 100. Not defined when 0 cases were reported (3,384 of the 51,408 scored forecasts, almost all congenital syphilis in small states); those forecasts still count in the interval scores.
- **Percentage error** (signed): (point − reported) / reported × 100. Negative means the forecast was below what was reported.
- **Coverage**: whether the reported value lies inside the 50% range (0.25 to 0.75 quantiles) and the 95% range (0.025 to 0.975 quantiles).
- **Weighted interval score (WIS)**: twice the average quantile (pinball) loss over the 23 quantiles. This is the score used by CDC-supported forecasting hubs. Lower is better; it rewards forecasts that are both accurate and appropriately uncertain.

Summaries:

- **MAPE / MdAPE**: mean and median absolute percentage error.
- **Bias**: median percentage error.
- **Coverage 50 / 95**: share of reported values inside each range (ideal: 50% and 95%).
- **Relative WIS**: for each state, a method's mean WIS divided by persistence's mean WIS on the same forecasts; then the geometric mean across states. Below 1 means better than persistence. Using a ratio for each state stops large states, which have large counts, from dominating.

## Comparing methods fairly

Compare methods on the same cells (states, infections, origins and horizons). The scoring script does this automatically for persistence. When a method leaves cells out, report which ones.
