# Changelog: State STI Forecast Benchmark

## 1.1.0 (@@RELEASE_DATE@@)

Built on panel version 1.1.0. All forecasts were regenerated, so every score differs from 1.0.0.

- **Headline relative WIS weights each indicator equally.** For each indicator and state, a method's mean WIS is divided by persistence's on the same forecasts, and the geometric mean is taken over states and indicators. In 1.0.0, WIS was first averaged over indicators within each state; since WIS is on the scale of the counts, chlamydia carried about 80–89% of the weight, and the damped trend's lower score in 2020–2021 (0.94) came from chlamydia alone. The 1.0.0 summary is still reported as `relative_wis_pooled`.
- **Maryland 2021 excluded.** Panel 1.1.0 leaves Maryland's 2021 counts blank because CDC flags them as suppressed (Maryland could not complete its 2021 reporting). They are no longer forecast targets, training data or errors used for the forecast ranges, and no Maryland forecast is made from an origin whose history includes 2021 (origins 2021–2023), for any method.
- **Forecasts from origin 2023** (targets 2024–2026) added: 65,880 forecasts in all. The archived forecast file is now frozen: `b1_baselines.py` regenerates into `forecasts/regenerated/` and checks the result against the fingerprint in `forecasts/MANIFEST.txt` instead of overwriting it.
- **Damped trend fit:** the one-step error for 2001 is no longer counted, because the starting trend is built from 2001.
- **Scoring script:** each submitted forecast is paired with the archived persistence forecast for exactly the same cell, and relative WIS is computed on each method's own paired forecasts (in 1.0.0, a file with several methods covering different cells could compare a method with persistence over other cells). Reference method names are reserved. Checks added for missing or infinite values, state FIPS codes and whole-number years. Forecasts that cannot be scored are listed with the reason. The bundled panel table is checked by its SHA-256 fingerprint. Later target years can be scored against a later panel with `--panel` and `--target-years`.
- **Reproducible arithmetic:** straight-line fits use the closed-form least-squares formula instead of `numpy.polyfit`, and logarithms and exponentials use Python's math library, to reduce numerical differences across computing environments; in tests with other NumPy and pandas versions the regenerated forecasts were identical (in 1.0.0 some `linear5` quantiles could differ by 0.01 between computers).
- **Outputs:** MdPE replaces "bias" in the tables; relative WIS shown to three decimals.
- **New:** `code/check_no_future_data.py` (data-leakage test), `data/panel_totals_wide.csv`, `LICENSE-DATA.md`.
- **Documentation** rewritten to match.

## 1.0.0 (2 December 2026)

First release: task rules, scoring script, six reference methods, 62,424 forecasts and their scores. On the release day, before the record had been viewed or downloaded, the damped-trend method was added to the five original methods and the archived files were replaced; the published 1.0.0 files contain all six methods. Adding it did not change the other methods, whose forecasts and quantiles do not depend on it.
