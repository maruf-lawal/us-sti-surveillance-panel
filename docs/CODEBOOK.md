# Codebook

This file defines every column in every output table, where it comes from and how it was computed.

## 1. `data/processed/sti_state_panel.csv` (main panel, long format)

One row = one geography × year × infection × sex × age group.

| Column | Type | Definition | Source or calculation |
|---|---|---|---|
| `level` | text | `national` (United States), `state` (50 states and DC) or `territory` (7 territories and freely associated states, as published by CDC; no Census population) | AtlasPlus geography ID: 5000 = national; FIPS code 60 or above = territory |
| `geography` | text | Jurisdiction name as CDC spells it | AtlasPlus ID dictionary |
| `fips` | text (2 characters) | State FIPS code; `00` = United States | AtlasPlus ID dictionary |
| `year` | integer | Calendar year of report, 2000–2024 | AtlasPlus year ID 522 = 2000 … 546 = 2024 |
| `indicator` | text | Infection or stage (see the table below) | AtlasPlus indicator ID, or derived |
| `sex` | text | `both`, `male` or `female`, as reported to CDC | AtlasPlus sex ID 601, 602, 603 |
| `age_group` | text | `all_ages`, `0-14`, `15-19`, `20-24`, `25-29`, `30-34`, `35-39`, `40-44`, `45-54`, `55-64`, `65+`, `unknown` | AtlasPlus age ID |
| `cases` | integer | Reported cases. Blank = not available or suppressed | AtlasPlus, unchanged |
| `cdc_rate` | decimal | CDC's published rate: per 100,000 population, except congenital syphilis, which is per 100,000 live births | AtlasPlus, unchanged. Derived rows: `cases` / `cdc_population` × 100,000 |
| `cdc_population` | integer | The denominator CDC used for `cdc_rate` (live births for congenital syphilis) | AtlasPlus, unchanged |
| `census_population` | integer | Resident population for the same place, year, sex and age group, from one consistent Census series. Blank for congenital syphilis, unknown age and territories | Census Population Estimates Program (see `DATA_NOTES.md`); single years of age summed to the CDC age group; all races and Hispanic origins combined |
| `rate_census_per_100k` | decimal | `cases` / `census_population` × 100,000, rounded to 2 decimals | Calculated |
| `rate_basis` | text | Unit of `cdc_rate` | Calculated |
| `suppression` | text | CDC's status for the cell: `Not Suppressed`, `Data not available`, `Data suppressed`, or `Derived (sum of CDC components)` | AtlasPlus suppression ID |
| `cases_available` | true/false | Whether `cases` has a value | Calculated |

### Indicators

| `indicator` | Meaning | AtlasPlus ID | State years with data |
|---|---|---|---|
| `chlamydia` | Chlamydia | 206 | 2000–2023 |
| `ps_syphilis` | Primary and secondary syphilis | 208 | 2000–2023 |
| `early_non_ps_syphilis` | Early non-primary, non-secondary syphilis | 213 | 2000–2023 |
| `early_syphilis` | Derived: `ps_syphilis` + `early_non_ps_syphilis` (only when both are present) | derived | 2000–2023 |
| `unknown_duration_late_syphilis` | Unknown-duration or late syphilis | 290 | 2018–2023 |
| `congenital_syphilis` | Congenital syphilis (both sexes, all ages only); rate per 100,000 live births | 214 | 2000–2023 |
| `total_syphilis` | Derived: the four syphilis indicators above (primary and secondary, early non-primary non-secondary, unknown-duration or late, and congenital) summed; both sexes, all ages only | derived | 2018–2023 |

National rows run to 2024 (CDC provisional). State rows for 2024 are present but blank, because state-level 2024 data were not in AtlasPlus at the time of download.

## 2. `data/processed/sti_state_panel_totals_wide.csv`

One row per geography × year (both sexes, all ages). Columns `<indicator>_cases` for each indicator above, plus `census_population` (total resident population).

## 3. `data/processed/census_population_by_state_sex_age.csv`

The Census denominators used above: `fips`, `year` (2000–2025), `sex`, `age_group`, `census_population`.

## 4. Quality-check files

| File | Contents |
|---|---|
| `qa_report.txt` | All checks in plain text, with PASS, WARN or FAIL for each |
| `qa_stats.json` | The same results in machine-readable form |
| `qa_spot_checks.csv` | Named values compared with CDC's published surveillance tables |
| `qa_large_year_changes.csv` | State totals that changed by 40% or more in one year (at least 1,000 cases in both years) |
| `qa_unknown_age.csv` | State-years where more than 10% of cases have unknown age |
