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
* Case counts and CDC's own rates/denominators are kept exactly as CDC reports them, with one
  exception: where CDC flags a cell "Data suppressed" but still returns a count (Maryland 2021,
  whose 2021 reporting could not be finalized), the count is kept in cases_as_returned and the
  analysis column cases is left blank. Derived totals are built from cases, so they are blank too.
* rate_source says where cdc_rate comes from: "CDC" for rates CDC publishes, "Calculated" for
  derived early and total syphilis (summed count / CDC's P&S denominator for the same group).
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
    # Counts CDC flags as suppressed are not used in analysis (kept in cases_as_returned)
    df["cases_as_returned"] = df.cases
    df.loc[df.suppression == "Data suppressed", "cases"] = np.nan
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
    df["rate_source"] = np.where(df.cdc_rate.notna(), "CDC", "")

    # Derived early and total syphilis (sum of component counts; only when all components present)
    key = ["level", "geography", "fips", "year", "sex", "age_group"]
    def derive(names, label):
        comp = df[df.indicator.isin(names)]
        s = comp.pivot_table(index=key, columns="indicator", values="cases", aggfunc="first", dropna=False)
        s = s.reindex(columns=names)
        r = comp.pivot_table(index=key, columns="indicator", values="cases_as_returned", aggfunc="first", dropna=False)
        r = r.reindex(index=s.index, columns=names)
        sup = (comp.assign(x=comp.suppression == "Data suppressed")
               .pivot_table(index=key, columns="indicator", values="x", aggfunc="first", dropna=False)
               .reindex(index=s.index, columns=names).fillna(False).astype(bool).any(axis=1))
        tot = pd.DataFrame({
            "cases": s.sum(axis=1, min_count=len(names)).where(s.notna().all(axis=1)),
            "cases_as_returned": r.sum(axis=1, min_count=len(names)).where(r.notna().all(axis=1)),
            "component_suppressed": sup}).reset_index()
        # one derived row wherever CDC returned at least one component count (as in v1.0.0)
        tot = tot[r.notna().any(axis=1).to_numpy()]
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
    der["suppression"] = np.select(
        [der.cases.notna(), der.component_suppressed],
        ["Derived (sum of CDC components)", "Derived: not available (a component is suppressed by CDC)"],
        "Derived: not available (a component is missing)")
    der["cases_available"] = der.cases.notna()
    # CDC population for derived rows = CDC denominator of the P&S row (same population)
    ps = df[df.indicator == "ps_syphilis"][key + ["cdc_population"]]
    der = der.merge(ps, on=key, how="left")
    der["cdc_rate"] = der.cases / der.cdc_population * 1e5
    der["rate_source"] = np.where(der.cdc_rate.notna(), "Calculated (summed count / CDC P&S denominator)", "")

    keep = ["level", "geography", "fips", "year", "indicator", "sex", "age_group", "cases",
            "cases_as_returned", "cdc_rate", "rate_source", "cdc_population", "census_population",
            "rate_census_per_100k", "rate_basis", "suppression", "cases_available"]
    panel = pd.concat([df[keep], der[keep]], ignore_index=True)
    order = ["chlamydia", "ps_syphilis", "early_non_ps_syphilis", "early_syphilis",
             "unknown_duration_late_syphilis", "congenital_syphilis", "total_syphilis"]
    panel["indicator"] = pd.Categorical(panel.indicator, order, ordered=True)
    panel = panel.sort_values(["level", "fips", "indicator", "year", "sex", "age_group"]).reset_index(drop=True)
    panel["cases"] = panel.cases.astype("Int64")
    panel["cases_as_returned"] = panel.cases_as_returned.astype("Int64")
    panel["cdc_population"] = panel.cdc_population.astype("Int64")
    panel["census_population"] = panel.census_population.round().astype("Int64")
    panel["rate_census_per_100k"] = panel.rate_census_per_100k.round(2)
    panel["cdc_rate"] = panel.cdc_rate.round(1)
    panel.to_csv(OUT / "sti_state_panel.csv", index=False)

    # Convenience files
    tot = panel[(panel.sex == "both") & (panel.age_group == "all_ages")]
    wide = tot.pivot_table(index=["level", "geography", "fips", "year"], columns="indicator",
                           values="cases", aggfunc="first", observed=True, dropna=False)
    wide.columns = [f"{c}_cases" for c in wide.columns]
    # keep a geography-year if CDC returned any count for it (so suppressed years stay visible)
    has_any = tot.groupby(["level", "geography", "fips", "year"]).cases_as_returned.apply(lambda x: x.notna().any())
    wide = wide[has_any.reindex(wide.index).fillna(False).astype(bool)]
    supp = (tot[tot.suppression.isin(["Data suppressed", "Derived: not available (a component is suppressed by CDC)"])]
            .groupby(["level", "geography", "fips", "year"]).indicator
            .apply(lambda x: ";".join(sorted(map(str, x)))).rename("suppressed_by_cdc"))
    wide = wide.join(supp).reset_index()
    wide["suppressed_by_cdc"] = wide.suppressed_by_cdc.fillna("")
    pop = cen[(cen.sex == "both") & (cen.age_group == "all_ages")][["fips", "year", "census_population"]]
    wide = wide.merge(pop, on=["fips", "year"], how="left")
    wide.to_csv(OUT / "sti_state_panel_totals_wide.csv", index=False)
    cen.sort_values(["fips", "year", "sex", "age_group"]).to_csv(OUT / "census_population_by_state_sex_age.csv", index=False)
    print(f"panel rows: {len(panel):,}  (AtlasPlus rows {n_raw:,} + derived {len(der):,})")


if __name__ == "__main__":
    main()
