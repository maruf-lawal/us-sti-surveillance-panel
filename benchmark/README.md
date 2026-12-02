# State STI Forecast Benchmark: baseline forecasts for U.S. state syphilis and chlamydia cases

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24755670.svg)](https://doi.org/10.5281/zenodo.24755670)

A fixed, open standard for judging forecasts of reported syphilis and chlamydia cases in U.S. states. It defines the forecasting task, the years and horizons that are scored and the scoring rules, and it publishes scored forecasts from six simple, standard methods. A new forecasting method is useful for this task only if it does better than these.

**Author:** Maruf Lawal, Independent Researcher (ORCID [0000-0002-8879-0267](https://orcid.org/0000-0002-8879-0267)), maruflawal07@gmail.com

**Data:** U.S. State Syphilis and Chlamydia Surveillance Panel, version 1.0.0, https://doi.org/10.5281/zenodo.24721064 (in the same repository, `data/processed/`). All case counts originate from CDC NCHHSTP AtlasPlus.

## The task at a glance

- **What is forecast:** reported annual cases, for each of the 50 states and DC, of four infections: chlamydia, primary and secondary (P&S) syphilis, early syphilis, and congenital syphilis.
- **How far ahead:** 1, 2 and 3 years after the latest year of data used (the "origin").
- **Which years are scored:** target years 2010–2023, reported in three periods: 2010–2019, 2020–2021 (years affected by the COVID-19 pandemic, scored separately), and 2022–2023.
- **What a forecast contains:** a point forecast and 23 quantiles (from 1% to 99%), so that both accuracy and the honesty of the forecast range can be scored.
- **The one rule:** a forecast made at origin year T may use only data for years up to and including T.

Full rules: `docs/TASK.md`. File format: `docs/SUBMISSION_FORMAT.md`.

## The six baseline methods

| Method | Point forecast |
|---|---|
| `persistence` | The latest year's count |
| `mean5` | Average of the latest five years |
| `linear5` | Straight-line trend through the latest five years |
| `loglinear5` | Constant percentage change fitted to the latest five years |
| `combination` | Equal-weight average of the four methods above |
| `damped` | Damped-trend exponential smoothing of log(cases + 1), using every year up to the origin; the trend flattens over the horizon instead of running on in a straight line |

Each method's forecast range comes from its own earlier errors, using only errors already known at the origin. Details: `docs/METHODS.md`.

## Main results

Relative weighted interval score (WIS) against persistence, all four infections and all horizons pooled (below 1 = better than persistence):

| Method | 2010–2019 | 2020–2021 | 2022–2023 |
|---|---|---|---|
| persistence | 1.00 | 1.00 | 1.00 |
| mean5 | 1.20 | 1.01 | 1.59 |
| linear5 | 1.55 | 1.06 | 1.14 |
| loglinear5 | 1.48 | 1.06 | 1.18 |
| combination | 1.17 | 1.01 | 1.07 |
| damped | 1.22 | 0.94 | 1.02 |

Persistence is hard to beat. Only the damped trend does better overall, and only in 2020–2021 (relative WIS 0.94), mainly through chlamydia (0.91). In 2022–2023 the damped trend is close (1.02) and in 2010–2019 it is worse (1.22). For single infections a few other methods are marginally better than persistence, for example `mean5` for P&S syphilis in all three periods (0.99). Persistence is not perfect, though. Its point forecasts were below what was reported in most cases (median error −14% in 2010–2019, when syphilis was rising), and its 95% ranges contained 87% of reported values in 2020–2021, short of the 95% target. Results for each infection, period, horizon and state are in `results/RESULTS.md` and the CSV files beside it.

![Relative WIS](figures/fig1_relative_wis.png)

## Scoring your own forecasts

1. Produce forecasts in the format in `docs/SUBMISSION_FORMAT.md` (one row per method, infection, state, origin and horizon). `forecasts/baseline_forecasts.csv` is a complete example.
2. Run:
   ```bash
   python benchmark/code/b2_score.py --forecasts my_forecasts.csv --out my_results
   ```
3. The file is checked for format problems first. Your forecasts are then scored on the cells you supplied, together with persistence on the same cells, and the summary tables are written to `my_results/`.

Please report results for the full set of scored cells, or say clearly which states, infections and years you left out.

## How to rebuild

From the repository root, after `pip install -r requirements.txt`:

```bash
./benchmark/run_benchmark.sh
```

| Script | Step |
|---|---|
| `benchmark/code/scoring.py` | Fixed rules and scoring functions (shared) |
| `benchmark/code/b1_baselines.py` | Make the baseline forecasts |
| `benchmark/code/b2_score.py` | Score forecasts |
| `benchmark/code/b3_report.py` | Results tables and figures |

## Files

| Path | Contents |
|---|---|
| `forecasts/baseline_forecasts.csv` | All 62,424 baseline forecasts (origins 2005–2022), with point forecasts and 23 quantiles. Forecasts for target years 2024 and 2025 are included but not yet scored, because state data for those years are not yet available. |
| `results/RESULTS.md` | Main results in plain tables |
| `results/summary_*.csv` | Summary scores by period, infection, horizon and state |
| `results/scores_by_forecast.csv` | Every scored forecast (51,408) with its reported value and scores |
| `figures/` | Relative WIS and 95% range coverage |
| `docs/` | Task rules, submission format, methods, limitations |
| `CHANGELOG.md` | Changes to this release |

## Licence and citation

Forecasts, results and figures: CC BY 4.0. Code: MIT. Please cite both the benchmark and the panel:

> Lawal, M. (2026). *State STI Forecast Benchmark: baseline forecasts for U.S. state syphilis and chlamydia cases* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24755670

> Lawal, M. (2026). *U.S. State Syphilis and Chlamydia Surveillance Panel, 2000–2024* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24721064

A machine-readable citation is in `CITATION.cff` in this folder.
