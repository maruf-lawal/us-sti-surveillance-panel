# Data notes

Where each source came from and how it was downloaded, so anyone can repeat it. The machine-readable log is `data/raw/PROVENANCE.txt`: one line per file with the download date, file name, size, SHA-256 fingerprint, source address and the exact request. All files in this release were downloaded on 1 December 2026.

## CDC NCHHSTP AtlasPlus (case counts)

- Public tool: https://gis.cdc.gov/grasp/nchhstpatlas/tables.html (about page: https://www.cdc.gov/nchhstp/about/atlasplus.html).
- The Tables page loads its data from a JSON service on the same server, found by recording the requests the public page makes in a browser:
  - `GET https://gis.cdc.gov/api/AtlasPlus/getInitData/00` returns the dictionary of every ID (indicators, years, geographies, sex, age groups, suppression codes). Saved as `data/raw/atlasplus_initdata.json`.
  - `POST https://gis.cdc.gov/api/AtlasPlus/qtOutputData` with the body `{"VariableIDs": "<comma-separated IDs>"}` returns every combination of the supplied IDs. Each returned row is `[indicator, year, geography, suppression, race, sex, age, transmission, rate, cases, population, ...]`.
- One request per infection per year: the United States plus 58 state-level geographies, all races, three sex categories, 12 age groups. This gives 125 files in `data/raw/atlasplus/`. The ID list for each request is in the provenance log.
- To check any value by hand, use the public Tables page: choose the STD indicator, year, geography and breakdown. It shows the same numbers.
- Terms: U.S. federal government work, public domain. Suggested citation: Centers for Disease Control and Prevention. NCHHSTP AtlasPlus. https://www.cdc.gov/nchhstp/about/atlasplus.html. Accessed 1 December 2026.

## U.S. Census Bureau, Population Estimates Program (denominators)

| Years | Census file | Saved in `data/raw/` as | Source |
|---|---|---|---|
| 2000–2009 | Intercensal estimates by sex and single year of age (`st-est00int-agesex.csv`) | `census_2000_2010_intercensal_agesex.csv` | https://www2.census.gov/programs-surveys/popest/datasets/2000-2010/intercensal/state/st-est00int-agesex.csv |
| 2010–2019 | Intercensal estimates by sex, race, Hispanic origin and single year of age (`sc-est2020int-alldata6.csv`) | `census_2010_2020_intercensal_alldata6.csv` | https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/intercensal/state/asrh/sc-est2020int-alldata6.csv |
| 2020–2024 | Vintage 2025 estimates, same breakdown (`sc-est2025-alldata6.csv`) | `census_2020_2025_v2025_alldata6.csv` | https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/asrh/sc-est2025-alldata6.csv |

July 1 resident population estimates. Totals across races combine the six race groups for all origins. National totals for 2000–2009 come from the file's U.S. rows; from 2010 onward they are the sum of the 50 states and DC. The Census files do not cover the territories, so territories have no Census population. Terms: public domain.

## Maryland 2021

The Maryland Department of Health reported that, because of a network security incident in December 2021, it was not able to complete its 2021 STI data reporting (Maryland Department of Health, Center for STI Prevention, 2022 annual report). CDC's own materials note that 2021 STD surveillance data were not available for Maryland. In AtlasPlus, Maryland's 2021 cells are flagged "Data suppressed" with no rate, yet a count is still returned (for example 30,452 chlamydia cases). From version 1.1.0 these counts are kept in `cases_as_returned` and left blank in `cases`. CDC's national totals for 2021 include them, which is why the state-to-national check uses counts as returned.

## Cross-check sources

National values were compared with CDC, Sexually Transmitted Infections Surveillance, 2024 (Provisional): https://www.cdc.gov/sti-statistics/annual/index.html. State values were compared with tables in CDC's Sexually Transmitted Infections Surveillance, 2023 (Tables 3, 9 and 10, and State Ranking Table 4) and Sexually Transmitted Infections Surveillance, 2022 (State Ranking Table 2). These are selected values, not a full comparison. The results are in `data/processed/qa_spot_checks.csv`.

## Snapshot

AtlasPlus is revised over time, so values for earlier years can change between downloads. For example, CDC's 2023 report gives 3,882 congenital syphilis cases nationally for 2023 and 235 for Florida; its later 2024 provisional report and AtlasPlus give 3,878 nationally, and AtlasPlus gives 236 for Florida. This release is a snapshot of AtlasPlus as served on 1 December 2026; the fingerprints in `PROVENANCE.txt` identify exactly which files were used.
