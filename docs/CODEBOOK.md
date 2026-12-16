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
| `cases` | integer | Reported cases, for analysis. Blank when CDC returned no count, when CDC flags the cell "Data suppressed" (Maryland 2021; the returned count is in `cases_as_returned`), or, for derived rows, when a component is blank | AtlasPlus, unchanged except suppressed cells |
| `cases_as_returned` | integer | The count exactly as AtlasPlus returned it, including counts in cells CDC flags as suppressed. Differs from `cases` only for Maryland 2021 (145 AtlasPlus cells and the derived rows built from them) | AtlasPlus, unchanged |
| `cdc_rate` | decimal | Rate per 100,000 population, except congenital syphilis, which is per 100,000 live births. See `rate_source` | AtlasPlus, unchanged; derived rows calculated |
| `rate_source` | text | `CDC` = rate published by CDC in AtlasPlus. `Calculated (summed count / CDC P&S denominator)` = derived early and total syphilis: the summed count divided by CDC's denominator for the P&S row of the same place, year, sex and age group (the same population). Blank when there is no rate | Calculated |
| `cdc_population` | integer | The denominator CDC used for `cdc_rate` (live births for congenital syphilis) | AtlasPlus, unchanged |
| `census_population` | integer | Resident population for the same place, year, sex and age group, from one consistent Census series. Blank for congenital syphilis, unknown age and territories | Census Population Estimates Program (see `DATA_NOTES.md`); single years of age summed to the CDC age group; all races and Hispanic origins combined |
| `rate_census_per_100k` | decimal | `cases` / `census_population` × 100,000, rounded to 2 decimals | Calculated |
| `rate_basis` | text | Unit of `cdc_rate` | Calculated |
| `suppression` | text | For AtlasPlus rows, CDC's own status, unchanged: `Not Suppressed`; `Data not available` (no count, or, for unknown-age rows, a count with no rate because there is no population for unknown age); `Data suppressed`. For derived rows: `Derived (sum of CDC components)`; `Derived: not available (a component is missing)`; `Derived: not available (a component is suppressed by CDC)` | AtlasPlus suppression ID, or calculated |
| `cases_available` | true/false | Whether `cases` has a value | Calculated |

### Indicators

| `indicator` | Meaning | AtlasPlus ID | State years with data |
|---|---|---|---|
| `chlamydia` | Chlamydia | 206 | 2000–2023 |
| `ps_syphilis` | Primary and secondary syphilis | 208 | 2000–2023 |
| `early_non_ps_syphilis` | Early non-primary, non-secondary syphilis | 213 | 2000–2023 |
| `early_syphilis` | Derived: `ps_syphilis` + `early_non_ps_syphilis` (only when both are present). CDC's surveillance definition of early syphilis combines these two stages | derived | 2000–2023 |
| `unknown_duration_late_syphilis` | Unknown-duration or late syphilis | 290 | 2018–2023 |
| `congenital_syphilis` | Congenital syphilis (both sexes, all ages only); rate per 100,000 live births | 214 | 2000–2023 |
| `total_syphilis` | Derived: the four syphilis indicators above (primary and secondary, early non-primary non-secondary, unknown-duration or late, and congenital) summed; both sexes, all ages only | derived | 2018–2023 |

National rows run to 2024 (CDC provisional). State rows for 2024 are present but blank, because state-level 2024 data were not in AtlasPlus at the time of download. National total syphilis is also available only from 2018.

### Row counts

| Part | Rows |
|---|---|
| AtlasPlus: chlamydia, P&S, early non-P&S, unknown-duration or late syphilis (4 × 59 geographies × 25 years × 3 sexes × 12 age groups) | 4 × 53,100 = 212,400 |
| AtlasPlus: congenital syphilis (both sexes, all ages only; 59 geographies × 25 years) | 1,475 |
| Derived early syphilis (a row wherever CDC returned at least one component count) | 47,751 |
| Derived total syphilis (both sexes, all ages, wherever CDC returned at least one component count) | 1,332 |
| **Total** | **262,958** |

Derived rows are absent for combinations where CDC returned no component count at all, and present but blank where a component is missing or suppressed. Of the 59 geographies, the Marshall Islands and Palau have no counts. The early non-P&S age breakdown is missing for some state-years in 2000–2002 (84 state × year × sex combinations); all-ages totals are complete.

### Unknown sex

The both-sexes count includes cases with unknown sex, so `both` minus `male` minus `female` is the number with unknown sex (0.23% of chlamydia cases across all state-years).

## 2. `data/processed/sti_state_panel_totals_wide.csv`

One row per geography × year (both sexes, all ages) for which CDC returned at least one count: 1,332 rows (national 25, states 1,224, territories 83). Columns `<indicator>_cases` for each indicator above (from `cases`, so blank where CDC suppressed the count), `suppressed_by_cdc` (indicators CDC flagged as suppressed for that geography-year, separated by `;`; empty otherwise) and `census_population` (total resident population).

## 3. `data/processed/census_population_by_state_sex_age.csv`

The Census denominators used above: `fips`, `year` (2000–2025), `sex`, `age_group`, `census_population`.

## 4. Quality-check files

| File | Contents |
|---|---|
| `qa_report.txt` | All checks in plain text, with PASS, WARN or FAIL for each |
| `qa_stats.json` | The same results in machine-readable form |
| `qa_spot_checks.csv` | Named values compared with CDC's published surveillance tables |
| `qa_large_year_changes.csv` | Chlamydia, P&S and early syphilis state totals that changed by 40% or more in one year, where at least 1,000 cases were reported in both years. A screening rule, not an error test |
| `qa_unknown_age.csv` | Chlamydia and P&S state-years with at least 100 cases in which more than 10% of cases have unknown age |
