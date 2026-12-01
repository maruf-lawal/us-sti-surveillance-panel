#!/usr/bin/env python3
"""
02_build.py - Turn the raw downloads into the state panel.

Plain-language summary: this script reads CDC's case counts and the Census
population counts that 01_fetch.py saved, puts them into one tidy table
(one row = one state, one year, one infection, one sex, one age group), adds
the matching Census population, and computes rates per 100,000 people.
Output: data/processed/sti_state_panel.csv (long format) plus two smaller
convenience files. You do not need to open this script.

Key rules (also in docs/CODEBOOK.md):
* Case counts and CDC's own rates/denominators are kept exactly as CDC reports them.
* census_population is computed independently from Census Bureau files:
    2000-2009 intercensal (st-est00int-agesex), 2010-2019 intercensal
    (sc-est2020int-alldata6), 2020-2024 Vintage 2025 (sc-est2025-alldata6).
  This gives one consistent denominator series for the whole period; CDC's
  denominators change vintage from year to year.
* rate_census_per_100k = cases / census_population * 1e5.
* Congenital syphilis rates are per 100,000 live births in CDC's data; no
  Census rate is computed for congenital syphilis (Census does not count births here).
* Derived infection 'early_syphilis' = primary & secondary + early non-primary non-secondary.
  Derived 'total_syphilis' = all four syphilis indicators (state totals, both sexes, all ages).
"""
import json
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

COLS = ["indicator_id", "year_id", "geo_id", "suppression_id", "race_id", "sex_id",
        "age_id", "trans_id", "cdc_rate", "cases", "cdc_population"]
INDICATOR = {206: "chlamydia", 208: "ps_syphilis", 213: "early_non_ps_syphilis",
             290: "unknown_duration_late_syphilis", 214: "congenital_syphilis"}
SEX = {601: "both", 602: "male", 603: "female"}
AGE = {651: "all_ages", 654: "0-14", 657: "15-19", 660: "20-24", 661: "25-29",
       663: "30-34", 664: "35-39", 666: "40-44", 668: "45-54", 669: "55-64",
       672: "65+", 673: "unknown"}
AGE_RANGE = {"all_ages": (0, 200), "0-14": (0, 14), "15-19": (15, 19), "20-24": (20, 24),
             "25-29": (25, 29), "30-34": (30, 34), "35-39": (35, 39), "40-44": (40, 44),
             "45-54": (45, 54), "55-64": (55, 64), "65+": (65, 200)}


def load_atlasplus():
    init = json.loads((RAW / "atlasplus_initdata.json").read_text())
    vv = {v["id"]: v for v in init["varvals"]}
    rows = []
    for f in sorted((RAW / "atlasplus").glob("*.json")):
        rows += json.loads(f.read_text())["sourcedata"]
    df = pd.DataFrame([r[:11] for r in rows], columns=COLS)
    df["indicator"] = df.indicator_id.map(INDICATOR)
    df["year"] = df.year_id.map(lambda i: int(vv[i]["name"]))
    df["geography"] = df.geo_id.map(lambda i: vv[i]["name"])
    df["fips"] = df.geo_id.map(lambda i: vv[i]["fips"] or "00")
    df["suppression"] = df.suppression_id.map(lambda i: vv[i]["name"])
    df["sex"] = df.sex_id.map(SEX)
    df["age_group"] = df.age_id.map(AGE)
    df["level"] = np.where(df.geo_id == 5000, "national",
                           np.where(df.fips.astype(int) >= 60, "territory", "state"))
    return df


def census_single_age():
    """Return long table fips, year, sex(both/male/female), age(0-85), pop."""
    sexmap = {0: "both", 1: "male", 2: "female"}
    a = pd.read_csv(RAW / "census_2000_2010_intercensal_agesex.csv", encoding="latin1")
    a = a[a.AGE != 999]
    a = a.melt(id_vars=["STATE", "SEX", "AGE"], value_vars=[f"POPESTIMATE{y}" for y in range(2000, 2010)],
               var_name="y", value_name="pop")
    parts = [a]
    for fname, years in [("census_2010_2020_intercensal_alldata6.csv", range(2010, 2020)),
                         ("census_2020_2025_v2025_alldata6.csv", range(2020, 2026))]:
        b = pd.read_csv(RAW / fname, encoding="latin1")
        b = b[b.ORIGIN == 0].groupby(["STATE", "SEX", "AGE"], as_index=False)[[f"POPESTIMATE{y}" for y in years]].sum()
        b = b.melt(id_vars=["STATE", "SEX", "AGE"], var_name="y", value_name="pop")
        us = b.groupby(["SEX", "AGE", "y"], as_index=False)["pop"].sum().assign(STATE=0)
        parts += [b, us]
    c = pd.concat(parts, ignore_index=True)
    c["year"] = c.y.str[-4:].astype(int)
    c["fips"] = c.STATE.map(lambda s: f"{s:02d}")
    c["sex"] = c.SEX.map(sexmap)
    return c[["fips", "year", "sex", "AGE", "pop"]]


def census_groups(c):
    out = []
    for g, (lo, hi) in AGE_RANGE.items():
        s = c[(c.AGE >= lo) & (c.AGE <= hi)].groupby(["fips", "year", "sex"], as_index=False)["pop"].sum()
        s["age_group"] = g
        out.append(s)
    return pd.concat(out).rename(columns={"pop": "census_population"})


def main():
    df = load_atlasplus()
    n_raw = len(df)
    cen = census_groups(census_single_age())
    df = df.merge(cen, on=["fips", "year", "sex", "age_group"], how="left")
    assert len(df) == n_raw, "join changed row count"
    cong = df.indicator == "congenital_syphilis"
    df.loc[cong, "census_population"] = np.nan
    df["rate_census_per_100k"] = df.cases / df.census_population * 1e5
    df["rate_basis"] = np.where(cong, "per 100,000 live births (CDC)", "per 100,000 population")
    df["cases_available"] = df.cases.notna()

    # Derived early and total syphilis (sum of component counts; only when all components present)
    key = ["level", "geography", "fips", "year", "sex", "age_group"]
    def derive(names, label):
        s = df[df.indicator.isin(names)].pivot_table(index=key, columns="indicator", values="cases", aggfunc="first")
        s = s.reindex(columns=names)
        tot = s.sum(axis=1, min_count=len(names)).where(s.notna().all(axis=1)).rename("cases").reset_index()
        tot["indicator"] = label
        return tot
    early = derive(["ps_syphilis", "early_non_ps_syphilis"], "early_syphilis")
    total = derive(["ps_syphilis", "early_non_ps_syphilis", "unknown_duration_late_syphilis", "congenital_syphilis"],
                   "total_syphilis")
    total = total[(total.sex == "both") & (total.age_group == "all_ages")]
    der = pd.concat([early, total])
    der = der.merge(cen, on=["fips", "year", "sex", "age_group"], how="left")
    der["rate_census_per_100k"] = der.cases / der.census_population * 1e5
    der["rate_basis"] = "per 100,000 population"
    der["suppression"] = np.where(der.cases.notna(), "Derived (sum of CDC components)", "Not available")
    der["cases_available"] = der.cases.notna()
    # CDC population for derived rows = CDC denominator of the P&S row (same population)
    ps = df[df.indicator == "ps_syphilis"][key + ["cdc_population"]]
    der = der.merge(ps, on=key, how="left")
    der["cdc_rate"] = der.cases / der.cdc_population * 1e5

    keep = ["level", "geography", "fips", "year", "indicator", "sex", "age_group", "cases",
            "cdc_rate", "cdc_population", "census_population", "rate_census_per_100k",
            "rate_basis", "suppression", "cases_available"]
    panel = pd.concat([df[keep], der[keep]], ignore_index=True)
    order = ["chlamydia", "ps_syphilis", "early_non_ps_syphilis", "early_syphilis",
             "unknown_duration_late_syphilis", "congenital_syphilis", "total_syphilis"]
    panel["indicator"] = pd.Categorical(panel.indicator, order, ordered=True)
    panel = panel.sort_values(["level", "fips", "indicator", "year", "sex", "age_group"]).reset_index(drop=True)
    panel["cases"] = panel.cases.astype("Int64")
    panel["cdc_population"] = panel.cdc_population.astype("Int64")
    panel["census_population"] = panel.census_population.round().astype("Int64")
    panel["rate_census_per_100k"] = panel.rate_census_per_100k.round(2)
    panel["cdc_rate"] = panel.cdc_rate.round(1)
    panel.to_csv(OUT / "sti_state_panel.csv", index=False)

    # Convenience files
    tot = panel[(panel.sex == "both") & (panel.age_group == "all_ages")]
    wide = tot.pivot_table(index=["level", "geography", "fips", "year"], columns="indicator",
                           values="cases", aggfunc="first", observed=True)
    wide.columns = [f"{c}_cases" for c in wide.columns]
    wide = wide.reset_index()
    pop = cen[(cen.sex == "both") & (cen.age_group == "all_ages")][["fips", "year", "census_population"]]
    wide = wide.merge(pop, on=["fips", "year"], how="left")
    wide.to_csv(OUT / "sti_state_panel_totals_wide.csv", index=False)
    cen.sort_values(["fips", "year", "sex", "age_group"]).to_csv(OUT / "census_population_by_state_sex_age.csv", index=False)
    print(f"panel rows: {len(panel):,}  (AtlasPlus rows {n_raw:,} + derived {len(der):,})")


if __name__ == "__main__":
    main()
