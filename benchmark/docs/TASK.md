# Task rules

These rules are fixed for version 1.1.0 of the benchmark. They are set in code in `benchmark/code/scoring.py`.

## What is forecast

| Item | Rule |
|---|---|
| Quantity | Reported annual cases (both sexes, all ages), as given in the panel's `sti_state_panel_totals_wide.csv` (bundled as `data/panel_totals_wide.csv`) |
| Places | The 50 states and the District of Columbia (FIPS codes as in the panel). National and territory rows are not scored. |
| Indicators | `chlamydia`, `ps_syphilis` (primary and secondary), `early_syphilis` (primary, secondary and early non-primary non-secondary; it therefore includes P&S syphilis), `congenital_syphilis` |
| Origin | The latest year of data a forecast may use |
| Horizons | 1, 2 and 3 years after the origin; `target_year` = `origin_year` + `horizon` |
| Scored target years | 2010–2023. 2010 is the first year for which the reference methods have forecast ranges at all three horizons. |
| Periods reported | By target year: 2010–2019; 2020–2021 (years affected by the COVID-19 pandemic); 2022–2023 |
| Forecast content | A point forecast and the 23 quantiles 0.01, 0.025, 0.05, 0.10, 0.15, …, 0.90, 0.95, 0.975, 0.99 (the quantile levels used by the US COVID-19 Forecast Hub) |

## The data rule

A forecast with origin T may use only reported values for years up to and including T. It may not use any value, summary, choice or setting that depends on later years. The reported values compared with forecasts are those in panel version 1.1.0; later revisions by CDC do not change the scores of this version.

This is a retrospective evaluation on one fixed data release. The values for past years are those in the 1 December 2026 extraction, which may include revisions made after each year was first reported, and reporting delays are not modelled. The results describe how methods perform under this controlled design, not how they would have performed in real time.

Maryland's 2021 counts, which CDC flags as suppressed because Maryland could not complete its 2021 reporting, are blank in panel 1.1.0. They are therefore not scored, and the reference methods make no Maryland forecast from an origin whose history includes 2021.

Methods that use other data sources (for example, testing volumes) are welcome, as long as the same rule applies to those sources and they are described.

## Scores

For each forecast with a reported value y and point forecast ŷ:

- **Absolute percentage error**: 100 × |ŷ − y| / y. Not defined when y = 0 (564 scored forecasts per method, 188 distinct state-indicator-years, almost all congenital syphilis); those forecasts still count in WIS and coverage.
- **Percentage error** (signed): 100 × (ŷ − y) / y. Negative means the forecast was below what was reported.
- **Coverage**: whether y lies inside the central 50% prediction interval (0.25 to 0.75 quantiles) and the central 95% prediction interval (0.025 to 0.975 quantiles).
- **Weighted interval score (WIS)**: (2 / 23) × Σ_q ρ_q(y − Q(q)) over the 23 quantile levels q, where Q(q) is the forecast quantile and ρ_q(u) = u (q − 1{u < 0}) is the quantile (pinball) loss (Bracher et al. 2021). Lower is better. WIS accounts for the width of the prediction intervals and penalises reported values that fall outside them; it is on the scale of the counts.

Summaries:

- **MAPE / MdAPE**: mean and median absolute percentage error.
- **MdPE**: median percentage error (direction of error).
- **Coverage 50 / 95**: share of reported values inside each interval (nominal 50% and 95%).
- **Relative WIS** (headline): each forecast is paired with the persistence forecast for the same indicator, state, origin, horizon and target year. For each indicator and state, the method's mean WIS is divided by persistence's mean WIS on the same paired forecasts; relative WIS is the geometric mean of these ratios over states and, when indicators are pooled, over indicators. Each state and each indicator therefore counts equally. Below 1 means lower WIS than persistence. Ratios with a zero mean WIS are undefined and are counted in `n_ratio_dropped` (none for the reference methods).
- **Pooled relative WIS**: the version 1.0.0 summary, in which WIS is first averaged over the four indicators within each state. Because WIS is on the scale of the counts, chlamydia dominates it. Reported for comparison.

WIS for a single forecast is a proper scoring rule; relative WIS is a comparative summary built from it. Differences between methods are descriptive: forecast errors are related across methods, horizons, years, indicators and states, and no significance tests are made.

## Comparing methods fairly

The scoring script compares every method with persistence on exactly the forecasts the method supplied. When a method leaves cells out, report which ones.
