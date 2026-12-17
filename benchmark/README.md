# State STI Forecast Benchmark: baseline forecasts for U.S. state syphilis and chlamydia cases

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24755669.svg)](https://doi.org/10.5281/zenodo.24755669)

This DOI always points to the latest version. Version 1.1.0: https://doi.org/10.5281/zenodo.25342117 · Version 1.0.0: https://doi.org/10.5281/zenodo.24755670

A fixed, open standard for comparing forecasts of reported syphilis and chlamydia cases in U.S. states. It defines the forecasting task, the years and horizons that are scored and the scoring rules, and it publishes scored forecasts from six simple reference methods against which other forecasting methods can be compared.

**Author:** Maruf Lawal, Independent Researcher (ORCID [0000-0002-8879-0267](https://orcid.org/0000-0002-8879-0267)), maruflawal07@gmail.com

**Data:** U.S. State Syphilis and Chlamydia Surveillance Panel, version 1.1.0, https://doi.org/10.5281/zenodo.25342115. A copy of the panel's wide table is bundled in `data/panel_totals_wide.csv`, checked by its SHA-256 fingerprint before scoring, so forecasts can be scored from this release alone. Regenerating the baseline forecasts from scratch also needs only this file. All case counts originate from CDC NCHHSTP AtlasPlus.

## What changed in version 1.1.0

- **Equal weight for each indicator** in the headline relative WIS. Version 1.0.0 averaged WIS over indicators within each state before comparing with persistence; because WIS is on the scale of the counts, chlamydia carried about 80–89% of the weight. The 1.0.0 summary is still reported, as "pooled relative WIS".
- **Maryland 2021** counts, which CDC flags as suppressed (Maryland could not complete its 2021 reporting), are not used: they are blank in panel 1.1.0, so they are neither forecast targets nor used for training or for the forecast ranges, and no Maryland forecast is made from an origin whose history includes 2021.
- **Forecasts from origin 2023** (targets 2024–2026) are added. Archived forecasts are frozen (`forecasts/MANIFEST.txt`).
- **Damped trend:** the fit no longer counts the second year's error, which depends on the starting trend.
- **Scoring script:** every submitted forecast is paired with the archived persistence forecast for exactly the same cell; reference method names are reserved; more format checks; forecasts that cannot be scored are listed with the reason.
- **Checks:** `code/check_no_future_data.py` tests that no forecast uses data from after its origin.

All forecasts were regenerated, so numbers differ from 1.0.0. See `CHANGELOG.md`.

## The task at a glance

- **What is forecast:** reported annual cases, for each of the 50 states and DC, of four surveillance indicators: chlamydia, primary and secondary (P&S) syphilis, early syphilis (P&S plus early non-primary, non-secondary syphilis, so it includes P&S), and congenital syphilis.
- **How far ahead:** 1, 2 and 3 years after the origin (the latest year of data used).
- **Which years are scored:** target years 2010–2023, reported in three periods: 2010–2019, 2020–2021 (years affected by the COVID-19 pandemic) and 2022–2023. 2010 is the first year for which all three horizons have forecast ranges.
- **What a forecast contains:** a point forecast and 23 quantiles (1% to 99%).
- **The data rule:** a forecast with origin T may use only data for years up to and including T. This is a retrospective evaluation on one fixed data release: it does not reconstruct what was known at each origin in real time.

Full rules: `docs/TASK.md`. File format: `docs/SUBMISSION_FORMAT.md`.

## The six reference methods

| Method | Point forecast |
|---|---|
| `persistence` | The latest year's count |
| `mean5` | Average of the latest five years |
| `linear5` | Straight-line trend through the latest five years |
| `loglinear5` | Constant percentage change fitted to the latest five years |
| `combination` | Equal-weight average of the four methods above |
| `damped` | Damped-trend exponential smoothing of log(cases + 1), using every year up to the origin |

Each method's forecast quantiles come from its own earlier errors, using only errors already known at the origin. Details: `docs/METHODS.md`.

## Main results

Relative weighted interval score (WIS) against persistence, all horizons pooled, each indicator and state weighted equally (below 1 = lower WIS than persistence):

| Method | 2010–2019 | 2020–2021 | 2022–2023 |
|---|---|---|---|
| persistence | 1.000 | 1.000 | 1.000 |
| mean5 | 1.068 | 1.030 | 1.194 |
| linear5 | 2.042 | 1.268 | 1.191 |
| loglinear5 | 1.562 | 1.352 | 1.390 |
| combination | 1.362 | 1.107 | 1.101 |
| damped | 1.192 | 1.065 | 1.150 |

Persistence had the lowest WIS in every period. For single indicators a few methods were slightly better: the damped trend for chlamydia in 2020–2021 (0.911) and 2022–2023 (0.968), the five-year mean for P&S syphilis in all three periods (about 0.99) and for early syphilis in 2020–2021 (0.954), and the combination for congenital syphilis in 2020–2021 (0.974). Under the version 1.0.0 summary, which chlamydia dominates, the damped trend scores 0.942 in 2020–2021. Persistence is not accurate in absolute terms: its point forecasts were below what was reported in most cases (median percentage error −13.9% in 2010–2019), and its 95% prediction intervals contained 86.8% of reported values in 2020–2021, mostly because chlamydia fell below them. Results by indicator, period, horizon and state are in `results/RESULTS.md` and the CSV files beside it.

![Relative WIS](figures/fig1_relative_wis.png)

## Scoring your own forecasts

1. Produce forecasts in the format in `docs/SUBMISSION_FORMAT.md` (one row per method, indicator, state, origin and horizon). `forecasts/baseline_forecasts.csv` is a complete example. Do not use the reference method names.
2. Run:
   ```bash
   python benchmark/code/b2_score.py --forecasts my_forecasts.csv --out my_results
   ```
3. The file is checked first. Each forecast is then paired with the archived persistence forecast for the same indicator, state, origin and horizon, each method's relative WIS is computed on its own paired forecasts, and the summary tables are written to `my_results/`. Forecasts that cannot be scored are listed in `my_results/not_scored.csv` with the reason.

Please report results for the full set of scored cells, or say clearly which states, indicators and years you left out.

## Archived forecasts for 2024–2026

`forecasts/baseline_forecasts.csv` includes forecasts for target years 2024 (2 and 3 years ahead from origins 2022 and 2021, and 1 year ahead from 2023), 2025 and 2026, made on the date recorded in `forecasts/MANIFEST.txt`. State-level counts for these years were not in the panel used. They are not scored in this version. Once a later panel version has these years, they can be scored without being regenerated:

```bash
python benchmark/code/b2_score.py --panel later_panel_totals_wide.csv --target-years 2024-2026 --out results_later
```

## How to rebuild

From the repository root, after `pip install -r requirements.txt` (exact versions):

```bash
./benchmark/run_benchmark.sh
```

This regenerates the forecasts and checks that they reproduce the archived file exactly (it does not overwrite it), then rescores them, redraws the figures and runs the future-data check.

| Script | Step |
|---|---|
| `benchmark/code/scoring.py` | Fixed rules and scoring functions (shared) |
| `benchmark/code/b1_baselines.py` | Make the baseline forecasts |
| `benchmark/code/b2_score.py` | Score forecasts |
| `benchmark/code/b3_report.py` | Results tables and figures |
| `benchmark/code/check_no_future_data.py` | Test that forecasts use no data from after their origin |

## Files

| Path | Contents |
|---|---|
| `data/panel_totals_wide.csv` | Reported values used (copy of panel 1.1.0's wide table) |
| `forecasts/baseline_forecasts.csv` | All 65,880 baseline forecasts (origins 2005–2023), with point forecasts and 23 quantiles |
| `forecasts/MANIFEST.txt` | Fingerprint and generation date of the archived forecasts |
| `results/RESULTS.md` | Main results in plain tables |
| `results/summary_*.csv` | Summary scores by period, indicator, horizon and state |
| `results/scores_by_forecast.csv` | Every scored forecast (51,264) with its reported value and scores |
| `results/not_scored.csv` | Forecasts not scored, with the reason |
| `figures/` | Relative WIS and 95% interval coverage |
| `docs/` | Task rules, submission format, methods, limitations |
| `CHANGELOG.md` | Changes between versions |

## Licence and citation

Forecasts, results and figures: CC BY 4.0. Code: MIT. The bundled panel table is CC BY 4.0 (from the panel release); its source data are U.S. government works. See `LICENSE-DATA.md`. Please cite both the benchmark and the panel:

> Lawal, M. (2026). *State STI Forecast Benchmark: baseline forecasts for U.S. state syphilis and chlamydia cases* (Version 1.1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25342117

> Lawal, M. (2026). *U.S. State Syphilis and Chlamydia Surveillance Panel, 2000–2024* (Version 1.1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25342115

A machine-readable citation is in `CITATION.cff` in this folder.
