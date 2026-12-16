# Forecast file format

A forecast file is a CSV with one row per forecast. `benchmark/forecasts/baseline_forecasts.csv` follows this format and can be used as a template.

| Column | Type | Content |
|---|---|---|
| `method` | text | A short name for your method (no spaces). The reference method names (`persistence`, `mean5`, `linear5`, `loglinear5`, `combination`, `damped`) are reserved |
| `indicator` | text | `chlamydia`, `ps_syphilis`, `early_syphilis` or `congenital_syphilis` |
| `fips` | text | Two-digit state FIPS code of one of the 50 states or DC, for example `01` for Alabama (leading zero kept) |
| `origin_year` | integer | Latest year of data used |
| `horizon` | integer | 1, 2 or 3 |
| `target_year` | integer | `origin_year` + `horizon` |
| `point` | number | Point forecast of reported cases |
| `q0.01`, `q0.025`, `q0.05`, `q0.1`, `q0.15`, `q0.2`, `q0.25`, `q0.3`, `q0.35`, `q0.4`, `q0.45`, `q0.5`, `q0.55`, `q0.6`, `q0.65`, `q0.7`, `q0.75`, `q0.8`, `q0.85`, `q0.9`, `q0.95`, `q0.975`, `q0.99` | number | Forecast quantiles of reported cases |

Requirements checked by the scoring script:

- all columns present;
- method names present, without spaces, and not a reserved name;
- indicators and state FIPS codes valid;
- `origin_year`, `horizon` and `target_year` whole numbers, horizon 1, 2 or 3, and `target_year` = `origin_year` + `horizon`;
- point forecast and every quantile present, numeric and finite;
- quantiles do not decrease from `q0.01` to `q0.99`;
- no negative values;
- no duplicate rows for the same method, indicator, state, origin and horizon.

Only forecasts whose target year is between 2010 and 2023 and that have a reported value are scored. Forecasts for other years can be included; the script lists every forecast it could not score, with the reason, in `not_scored.csv`.

If your method gives only a point forecast, it cannot be scored on WIS or coverage. In that case, set every quantile equal to the point forecast; the WIS then equals the absolute error, and coverage will be close to zero.
