# Limitations

1. **Reported cases, not infections.** The benchmark scores forecasts of reported cases. These depend on testing, screening, diagnosis and reporting as well as on infections, so a good score means a method anticipates reported numbers well, not necessarily changes in infections. A model of infections needs a link to reported cases before it can be scored here.

2. **One fixed data release, evaluated retrospectively.** Reported values come from panel version 1.1.0 (AtlasPlus as served on 1 December 2026). Past values may include revisions made after they were first reported, and the benchmark does not reconstruct what was known at each origin or model reporting delays. Results describe retrospective performance under this design, not real-time performance.

3. **No state data after 2023.** The latest scored year is 2023. Forecasts for 2024–2026 are archived but not scored; a later version can score them against a later panel.

4. **Unusual years.** 2020 and 2021 saw large, pandemic-related changes in testing, care and reporting. They are scored but reported separately. Periods are defined by target year, so most forecasts for 2020–2021 were made from data ending before 2020.

5. **Few test years in the later periods.** 2020–2021 and 2022–2023 each contain only two target years, so their results are less certain than those for 2010–2019 and comparisons between periods are descriptive.

6. **Small counts.** Congenital syphilis and some syphilis counts in less populous states are small, often zero. Percentage errors are undefined at zero (25.7% of scored congenital syphilis forecasts) and unstable for small counts; WIS and coverage include every forecast.

7. **Simple pooled forecast ranges.** The reference ranges use errors pooled across states, so they are the same width in relative terms for every state, and an extreme error in one state can widen the ranges in others. Quantiles at the extremes rest on few errors, especially at early origins. They are a transparent reference, not an optimal method, and results depend partly on these choices.

8. **Overlapping and unequal indicators.** Early syphilis includes P&S syphilis, so the four indicators are not separate infections. WIS is on the scale of the counts, so pooling raw WIS across indicators lets chlamydia dominate; the headline relative WIS weights indicators equally for this reason.

9. **Exploratory damped trend.** The damped trend was added after the first results showed very wide `linear5` ranges. Its comparative performance should be checked on later years.

10. **Forecasts are not independent.** Forecast errors are related across methods, horizons, years, indicators and states, so differences between methods are descriptive, not formal tests.

11. **Maryland 2021.** Maryland's 2021 counts are excluded because CDC flags them as suppressed; Maryland therefore has no forecasts from origins 2021–2023.

12. **Scope.** The benchmark covers four indicators, annual data and 1–3 year horizons for states only. Performance may differ for weekly or monthly data, smaller areas, age or sex groups, rates, or other infections.
