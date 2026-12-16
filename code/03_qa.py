#!/usr/bin/env python3
"""
03_qa.py - Quality checks on the state panel.

Plain-language summary: this script checks the panel for problems before
anyone trusts it. It counts rows, checks that the states add up to the
national total, that age groups and sexes add up, that CDC's population
figures agree with the Census Bureau's, and compares a set of named values
with CDC's own published tables. Results go to data/processed/qa_report.txt
(read this) and data/processed/qa_stats.json (machine-readable).
"""
import json
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
P = pd.read_csv(OUT / "sti_state_panel.csv", dtype={"fips": str})
lines, stats, fails, warns = [], {}, [], []


def say(s=""):
    lines.append(s)
    print(s)


def check(name, ok, detail=""):
    say(f"[{'PASS' if ok else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")
    if not ok:
        fails.append(name)


say("QA REPORT - U.S. State Syphilis and Chlamydia Surveillance Panel")
say("=" * 60)

# 1. Row counts
say("\n1. Row counts")
for lvl, g in P.groupby("level"):
    say(f"  {lvl:9s} rows {len(g):>8,}  geographies {g.geography.nunique():>3}  years {g.year.min()}-{g.year.max()}")
st = P[P.level == "state"]
n_geo = st.geography.nunique()
check("51 jurisdictions (50 states + DC) at state level", n_geo == 51, f"found {n_geo}")
stats["n_states"] = int(n_geo)
stats["n_rows_total"] = int(len(P))
stats["n_rows_state"] = int(len(st))

# 2. Availability by year (state, both sexes, all ages)
say("\n2. State-level availability (both sexes, all ages), by year")
tot = st[(st.sex == "both") & (st.age_group == "all_ages")]
av = tot.groupby(["indicator", "year"]).cases.apply(lambda x: int(x.notna().sum())).unstack()
say(av.to_string())
last_state_year = int(tot[tot.cases.notna()].year.max())
stats["last_state_year"] = last_state_year
first_late = int(av.loc["unknown_duration_late_syphilis"][lambda x: x > 0].index.min())
stats["first_state_year_late_syphilis"] = first_late
say(f"  note: unknown-duration/late syphilis (and so total syphilis) is available by state only from {first_late}")
av_ret = tot.groupby(["indicator", "year"], observed=True).cases_as_returned.apply(lambda x: int(x.notna().sum())).unstack()
check("CDC returned state counts for all 51 jurisdictions, 2000-2023, for chlamydia and P&S syphilis",
      bool((av_ret.loc[["chlamydia", "ps_syphilis"], list(range(2000, 2024))] == 51).all().all()))
say("  (in the cases column, Maryland 2021 is blank because CDC flags it as suppressed; see 2b)")
check("No state-level 2024 counts in this AtlasPlus extraction (expected)", bool((av[2024].fillna(0) == 0).all()),
      "national 2024 values are provisional; state 2024 values were not in AtlasPlus at download")

# 2b. Counts CDC flags as suppressed
say("\n2b. Cells CDC flags 'Data suppressed' but for which it still returns a count")
sup = P[(P.suppression == "Data suppressed") & P.cases_as_returned.notna()]
say(sup.groupby(["geography", "year", "indicator"], observed=True).size().rename("cells").to_string()
    if len(sup) else "  none")
say("  These counts are kept in cases_as_returned; cases is blank, and derived totals that use them are blank.")
check("Suppressed counts are blank in cases", bool(sup.cases.isna().all()), f"{len(sup)} cells")
stats["n_suppressed_cells_with_count"] = int(len(sup))
say("  Note: 'Data not available' with a count occurs only for unknown-age rows. CDC gives no rate for")
say("  them (no population for unknown age); the counts are valid and are used in the age checks below.")
dna = P[(P.suppression == "Data not available") & P.cases.notna()]
check("'Data not available' rows with counts are all unknown-age rows", bool((dna.age_group == "unknown").all()),
      f"{len(dna):,} rows")

# 3. States sum to national
say("\n3. Sum of 50 states + DC vs national total (both sexes, all ages)")
say("  Uses counts as returned by CDC (CDC's national totals include Maryland 2021), and only")
say("  indicator-years with a count for all 51 jurisdictions.")
nat = (P[(P.level == "national") & (P.sex == "both") & (P.age_group == "all_ages")]
       .set_index(["indicator", "year"]).cases_as_returned)
ssum = tot.groupby(["indicator", "year"], observed=True).cases_as_returned.sum(min_count=51)
cmp_ = pd.concat([ssum.rename("states"), nat.rename("national")], axis=1).dropna()
cmp_["diff"] = cmp_.states - cmp_.national
cmp_["diff_pct"] = (cmp_.states / cmp_.national - 1) * 100
n_exact = int((cmp_["diff"] == 0).sum())
say(f"  compared {len(cmp_)} indicator-years; exact matches {n_exact}; largest difference {cmp_.diff_pct.abs().max():.3f}%")
say(cmp_[cmp_["diff"] != 0].to_string() if n_exact < len(cmp_) else "  no differences")
check("States sum exactly to the national total in every comparable indicator-year", n_exact == len(cmp_),
      f"{n_exact} of {len(cmp_)}")
stats["state_sum_vs_national_n"] = int(len(cmp_))
stats["state_sum_vs_national_exact"] = n_exact

# 4. Age groups sum to all ages; sexes sum to both
say("\n4. Internal consistency")
# Age check: every indicator with age breakdowns; uses counts as returned; requires all ten age
# groups plus unknown age to be present (incomplete sets are reported separately, not compared).
AGE_IND = ["chlamydia", "ps_syphilis", "early_non_ps_syphilis", "early_syphilis", "unknown_duration_late_syphilis"]
keys = ["geography", "indicator", "year", "sex"]
agesub = st[(st.age_group != "all_ages") & st.indicator.isin(AGE_IND)]
g = agesub.groupby(keys, observed=True).cases_as_returned
a_sum = g.sum(min_count=1)
n_age = g.count()
a_all = st[(st.age_group == "all_ages") & st.indicator.isin(AGE_IND)].set_index(keys).cases_as_returned
j = pd.concat([a_sum.rename("sum_ages"), n_age.rename("n_groups"), a_all.rename("all_ages")], axis=1)
j = j[j.all_ages.notna()]
complete = j[j.n_groups == 11]
incomplete = j[(j.n_groups > 0) & (j.n_groups < 11)]
n_exact_age = int((complete.sum_ages == complete.all_ages).sum())
say(f"  age groups (10 groups + unknown) vs all-ages total: {n_exact_age:,} of {len(complete):,} complete sets match exactly")
say("  by indicator: " + ", ".join(f"{k} {int(v):,}" for k, v in complete.groupby(level="indicator", observed=True).size().items()))
say(f"  incomplete age sets (some age groups missing), not compared: {len(incomplete):,}")
if len(incomplete):
    say("    " + incomplete.reset_index().groupby(["indicator", "year"], observed=True).size().to_string().replace("\n", "\n    "))
check("Age groups sum exactly to the all-ages total in every complete set", n_exact_age == len(complete),
      f"{n_exact_age} of {len(complete)}")
stats["age_sum_n_complete"] = int(len(complete))
stats["age_sum_exact"] = n_exact_age
stats["age_sum_n_incomplete"] = int(len(incomplete))
sx = st[(st.age_group == "all_ages") & st.indicator.isin(["chlamydia", "ps_syphilis", "early_non_ps_syphilis"])]
sw = sx.pivot_table(index=["geography", "indicator", "year"], columns="sex", values="cases", aggfunc="first").dropna()
unk = (sw.both - sw.male - sw.female)
check("Male + female never exceeds both-sexes total", bool((unk >= 0).all()), f"min unknown-sex cases {unk.min():.0f}")
stats["unknown_sex_share_chlamydia_pct"] = round(float(unk.xs("chlamydia", level="indicator").sum() /
                                                    sw.both.xs("chlamydia", level="indicator").sum() * 100), 2)
say(f"  cases with unknown sex (chlamydia, all state-years): {stats['unknown_sex_share_chlamydia_pct']}%")
check("No negative case counts", bool((P.cases.dropna() >= 0).all()))
check("No duplicate rows", not P.duplicated(["level", "geography", "year", "indicator", "sex", "age_group"]).any())

# 5. Census join
say("\n5. Census population join")
need = st[(st.indicator != "congenital_syphilis") & (st.age_group != "unknown")]
mr = float(need.census_population.notna().mean() * 100)
check("Census population found for every state x year x sex x age row", mr == 100.0, f"match rate {mr:.2f}%")
stats["census_match_rate_pct"] = round(mr, 2)
r = need.dropna(subset=["cdc_population", "census_population"])
r = r[(r.sex == "both") & (r.age_group == "all_ages") & (r.indicator == "chlamydia")]
ratio = (r.cdc_population / r.census_population - 1) * 100
say(f"  CDC vs Census total-population difference, state-years: median {ratio.median():.2f}%, "
    f"5th-95th pct {ratio.quantile(.05):.2f}% to {ratio.quantile(.95):.2f}%, max |diff| {ratio.abs().max():.2f}%")
by_decade = r.assign(d=ratio).groupby(pd.cut(r.year, [1999, 2009, 2019, 2024])).d.agg(["median", lambda x: x.abs().max()])
say("  by period (median, max |diff|):\n" + by_decade.to_string())
check("CDC and Census state totals agree within 5% in every state-year", ratio.abs().max() < 5,
      f"max {ratio.abs().max():.2f}%")
stats["cdc_vs_census_pop_median_diff_pct"] = round(float(ratio.median()), 2)
stats["cdc_vs_census_pop_max_abs_diff_pct"] = round(float(ratio.abs().max()), 2)
rr = need.dropna(subset=["cdc_rate", "rate_census_per_100k"])
rr = rr[(rr.cases >= 20) & (rr.rate_source == "CDC")]   # only rates CDC publishes
rdiff = (rr.rate_census_per_100k / rr.cdc_rate - 1) * 100
stats["rate_diff_median_pct"] = round(float(rdiff.median()), 2)
stats["rate_diff_p95_abs_pct"] = round(float(rdiff.abs().quantile(.95)), 2)
say(f"  Census-based vs CDC-published rate (cells with >=20 cases): median diff {rdiff.median():.2f}%, 95th pct |diff| {rdiff.abs().quantile(.95):.2f}%")

# 6. Range checks
say("\n6. Range checks (state, both sexes, all ages, Census-based rate per 100k)")
for ind in ["chlamydia", "ps_syphilis", "early_syphilis", "total_syphilis"]:
    x = tot[tot.indicator == ind]
    i_max = x.rate_census_per_100k.idxmax(); i_min = x.rate_census_per_100k.idxmin()
    say(f"  {ind:15s} min {x.rate_census_per_100k.min():8.1f} ({x.loc[i_min, 'geography']} {x.loc[i_min, 'year']})"
        f"  max {x.rate_census_per_100k.max():8.1f} ({x.loc[i_max, 'geography']} {x.loc[i_max, 'year']})")
check("All Census-based rates below 5,000 per 100k for all-ages totals", bool((tot.rate_census_per_100k.dropna() < 5000).all()))

# 6b. Possible reporting artifacts: large one-year jumps in big counts
say("\n6b. Year-over-year changes of 40% or more (state totals with at least 1,000 cases in both years)")
jj = tot[tot.indicator.isin(["chlamydia", "ps_syphilis", "early_syphilis"])].sort_values("year")
jj = jj.assign(prev=jj.groupby(["geography", "indicator"]).cases.shift())
jj = jj[(jj.cases >= 1000) & (jj.prev >= 1000)]
jj = jj.assign(change_pct=(jj.cases / jj.prev - 1) * 100)
flag = jj[jj.change_pct.abs() >= 40][["geography", "indicator", "year", "prev", "cases", "change_pct"]]
say(flag.round(1).to_string(index=False) if len(flag) else "  none")
say("  Flagged for review only; values are as served by AtlasPlus and are not altered. Large changes")
say("  may reflect changes in transmission, testing or reporting. Thresholds (40%, 1,000 cases in both")
say("  years, three indicators) are screening choices for this panel, not external standards.")
flag.to_csv(OUT / "qa_large_year_changes.csv", index=False)
stats["n_large_year_changes"] = int(len(flag))

# 6c. Unknown age
say("\n6c. Share of cases with unknown age above 10% (state totals, both sexes)")
ua = st[(st.sex == "both") & st.age_group.isin(["unknown", "all_ages"]) & st.indicator.isin(["chlamydia", "ps_syphilis"])]
ua = ua.pivot_table(index=["geography", "indicator", "year"], columns="age_group", values="cases").dropna()
ua["unknown_pct"] = ua["unknown"] / ua["all_ages"] * 100
hi_ua = ua[(ua.unknown_pct > 10) & (ua.all_ages >= 100)].reset_index()
say(hi_ua.round(1).to_string(index=False) if len(hi_ua) else "  none")
say("  Screening rule: chlamydia and P&S syphilis, state-years with at least 100 cases and more than 10%")
say("  of unknown age. Age-specific counts in these cells undercount every age group; all-ages totals")
say("  are unaffected.")
hi_ua.to_csv(OUT / "qa_unknown_age.csv", index=False)
stats["n_high_unknown_age_cells"] = int(len(hi_ua))

# 7. Cross-checks against CDC published tables
say("\n7. Named spot checks against CDC published tables")
ref = [
    # (geography, year, indicator, sex, expected cases, source)
    ("United States", 2024, "chlamydia", "both", 1515985, "CDC STI Surveillance 2024 (Provisional), national table"),
    ("United States", 2024, "chlamydia", "male", 564489, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2024, "chlamydia", "female", 943890, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2020, "chlamydia", "both", 1579885, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2024, "ps_syphilis", "both", 41496, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2024, "ps_syphilis", "male", 29575, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2023, "ps_syphilis", "both", 53007, "CDC STI Surveillance 2024 (Provisional); 2023 report Table 9"),
    ("United States", 2022, "ps_syphilis", "both", 59016, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2024, "congenital_syphilis", "both", 3941, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2023, "congenital_syphilis", "both", 3878, "CDC STI Surveillance 2024 (Provisional)"),
    ("United States", 2024, "total_syphilis", "both", 190242, "CDC STI Surveillance 2024 (Provisional), all stages of syphilis"),
    ("Alabama", 2023, "ps_syphilis", "both", 1460, "CDC STI Surveillance 2023, Table 10"),
    ("California", 2023, "ps_syphilis", "both", 6348, "CDC STI Surveillance 2023, Table 10"),
    ("District of Columbia", 2023, "ps_syphilis", "both", 271, "CDC STI Surveillance 2023, Table 10"),
    ("South Dakota", 2023, "ps_syphilis", "both", 675, "CDC STI Surveillance 2023, Table 9"),
    ("Georgia", 2019, "ps_syphilis", "both", 1750, "CDC STI Surveillance 2023, Table 10"),
    ("Alabama", 2023, "total_syphilis", "both", 3794, "CDC STI Surveillance 2023, Table 3"),
    ("California", 2019, "total_syphilis", "both", 28811, "CDC STI Surveillance 2023, Table 3"),
    ("Florida", 2023, "total_syphilis", "both", 18799, "CDC STI Surveillance 2023, Table 3"),
    ("Florida", 2023, "congenital_syphilis", "both", 235, "CDC STI Surveillance 2023, State Ranking Table 4"),
    ("Louisiana", 2022, "chlamydia", "both", 36200, "CDC STI Surveillance 2022, State Ranking Table 2"),
    ("Mississippi", 2022, "chlamydia", "both", 22968, "CDC STI Surveillance 2022, State Ranking Table 2"),
    ("Alaska", 2022, "chlamydia", "both", 5338, "CDC STI Surveillance 2022, State Ranking Table 2"),
]
spot = []
for geo, yr, ind, sex, exp, src in ref:
    row = P[(P.geography == geo) & (P.year == yr) & (P.indicator == ind) & (P.sex == sex) & (P.age_group == "all_ages")]
    got = row.cases.iloc[0] if len(row) else np.nan
    ok = (not pd.isna(got)) and int(got) == exp
    spot.append(dict(geography=geo, year=yr, indicator=ind, sex=sex, panel=None if pd.isna(got) else int(got),
                     published=exp, match=ok, source=src))
    if ok:
        check(f"{geo} {yr} {ind} {sex}: panel {int(got):,} = published {exp:,}", True)
    else:
        say(f"[WARN] {geo} {yr} {ind} {sex}: panel {got} vs published {exp:,} ({src}). "
            "Value kept as served by AtlasPlus at download.")
        warns.append(f"{geo} {yr} {ind}: panel {got} vs report {exp}")
say("  Note on Florida 2023: the panel's congenital syphilis count (236) is one more than in the 2023")
say("  report (235), which accounts for the one-case difference in total syphilis (18,800 vs 18,799).")
say("  CDC's 2024 provisional report also revised the 2023 national congenital total (3,878, as in the")
say("  panel) from the 3,882 printed in the 2023 report, so the difference is consistent with a later")
say("  revision; the panel keeps the value as served.")
pd.DataFrame(spot).to_csv(OUT / "qa_spot_checks.csv", index=False)
stats["spot_checks_n"] = len(spot)
stats["spot_checks_matched"] = int(sum(s["match"] for s in spot))

# 8. Headline numbers used in the documents
n = P[(P.level == "national") & (P.sex == "both") & (P.age_group == "all_ages")].set_index(["indicator", "year"])
cs = n.loc["congenital_syphilis"]
ps = n.loc["ps_syphilis"]
stats.update({
    "nat_2024_chlamydia": int(n.loc[("chlamydia", 2024), "cases"]),
    "nat_2024_total_syphilis": int(n.loc[("total_syphilis", 2024), "cases"]),
    "nat_2024_congenital": int(cs.loc[2024, "cases"]),
    "nat_2024_congenital_rate": float(cs.loc[2024, "cdc_rate"]),
    "nat_congenital_change_2023_2024_pct": round(float(cs.loc[2024, "cases"] / cs.loc[2023, "cases"] * 100 - 100), 1),
    "nat_ps_change_2023_2024_pct": round(float(ps.loc[2024, "cases"] / ps.loc[2023, "cases"] * 100 - 100), 1),
    "nat_congenital_change_2014_2024_pct": round(float(cs.loc[2024, "cases"] / cs.loc[2014, "cases"] * 100 - 100), 0),
    "nat_congenital_2014": int(cs.loc[2014, "cases"]),
})
say("\n8. Headline national figures (for documents)")
for k, v in stats.items():
    if k.startswith("nat_"):
        say(f"  {k}: {v}")

say("\n" + "=" * 60)
say(f"RESULT: {len(fails)} failed check(s)" + (": " + "; ".join(fails) if fails else ""))
say(f"WARNINGS: {len(warns)}" + (": " + "; ".join(warns) if warns else ""))
stats["qa_failed_checks"] = len(fails)
stats["qa_warnings"] = warns
(OUT / "qa_report.txt").write_text("\n".join(lines) + "\n")
(OUT / "qa_stats.json").write_text(json.dumps(stats, indent=2))
