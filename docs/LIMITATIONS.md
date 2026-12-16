# Limitations

Read this before citing or using the panel.

1. **Reported cases, not infections.** All counts are cases diagnosed and reported to CDC. Changes in testing, screening, diagnosis and reporting move these numbers as well as changes in infections. Reported counts in 2020–2021 may partly reflect pandemic-related disruptions to testing and reporting.

2. **No state data for 2024.** State-level 2024 data were not in AtlasPlus when this release was downloaded (some states publish their own figures). The panel covers states for 2000–2023 and the nation for 2000–2024, with 2024 values provisional.

3. **Late and unknown-duration syphilis by state starts in 2018** in AtlasPlus, so "total syphilis" by state covers 2018–2023 only.

4. **AtlasPlus is revised over time, and this is one snapshot.** Values for past years can change between downloads. Florida's 2023 congenital syphilis count in AtlasPlus is one case higher than in CDC's printed 2023 report, which carries through to total syphilis. This release is a snapshot taken on 1 December 2026; see `DATA_NOTES.md`.

5. **Maryland 2021 is not finalized.** CDC flags these cells as suppressed because Maryland could not complete its 2021 reporting. The returned counts are kept in `cases_as_returned` but are blank in `cases`.

6. **Two population denominators.** `cdc_rate` uses CDC's denominators, which change Census vintage from year to year. `rate_census_per_100k` uses one consistent Census series for the whole period. The two agree closely (state totals within 5% in every state-year; median difference −0.14%) but are not identical.

7. **Sex and age as reported.** Sex is the sex reported to CDC. Cases with unknown sex appear only in the both-sexes totals (0.23% of chlamydia cases). Cases with unknown age appear in the `unknown` age group. Unknown age does not affect all-ages totals. In a few state-years this group is large, for example more than half of chlamydia cases in Maine (2019–2023) and Maryland (2023), so age-specific counts there undercount every age group. These cells are listed in `data/processed/qa_unknown_age.csv`.

8. **Sudden jumps.** Nineteen state totals (chlamydia, P&S or early syphilis, with at least 1,000 cases in both years) changed by 40% or more in a single year. The values match AtlasPlus; such jumps may reflect changes in transmission, testing or reporting. They are listed in `data/processed/qa_large_year_changes.csv`.

9. **Suppressed and small counts.** Some cells are suppressed or unavailable in AtlasPlus and are left blank. Rates based on small counts, common in less populous states, can change greatly from year to year.

10. **Territories have no Census rate.** The panel includes territories as CDC publishes them, but the Census files used do not cover them, so they have CDC rates only.
