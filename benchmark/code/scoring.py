"""
scoring.py - Shared definitions and scoring rules for the forecast benchmark.

Plain-language summary: this file holds the fixed rules of the benchmark (which
states, infections, years and horizons are scored, which quantiles a forecast
must give) and the functions that score a forecast against what was reported.
It is used by the other scripts and by anyone scoring their own forecasts.
"""
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]          # repository root
BENCH = ROOT / "benchmark"
PANEL = ROOT / "data/processed/sti_state_panel_totals_wide.csv"
PANEL_DOI = "10.5281/zenodo.24721064"

INDICATORS = ["chlamydia", "ps_syphilis", "early_syphilis", "congenital_syphilis"]
HORIZONS = [1, 2, 3]
FIRST_ORIGIN = 2004            # earliest year with 5 years of history (2000-2004)
TARGET_YEARS = range(2010, 2024)  # scored target years
PERIODS = {"2010-2019": range(2010, 2020), "2020-2021": range(2020, 2022), "2022-2023": range(2022, 2024)}
QUANTILES = [0.01, 0.025, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
             0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.975, 0.99]
QCOLS = [f"q{q:g}" for q in QUANTILES]
KEY = ["method", "indicator", "fips", "origin_year", "horizon"]


def load_truth():
    """Reported annual cases for the 50 states and DC, long format."""
    p = pd.read_csv(PANEL, dtype={"fips": str})
    p = p[p.level == "state"]
    t = p.melt(id_vars=["fips", "geography", "year"], value_vars=[f"{i}_cases" for i in INDICATORS],
               var_name="indicator", value_name="cases")
    t["indicator"] = t.indicator.str.replace("_cases", "", regex=False)
    return t.dropna(subset=["cases"]).astype({"cases": float}).reset_index(drop=True)


def validate(sub):
    """Check a forecast file against the required format. Returns a list of problems."""
    probs = []
    need = KEY + ["target_year", "point"] + QCOLS
    miss = [c for c in need if c not in sub.columns]
    if miss:
        return [f"missing columns: {miss}"]
    if not sub.indicator.isin(INDICATORS).all():
        probs.append("unknown indicator values")
    if not sub.horizon.isin(HORIZONS).all():
        probs.append("horizon must be 1, 2 or 3")
    if not (sub.target_year == sub.origin_year + sub.horizon).all():
        probs.append("target_year must equal origin_year + horizon")
    if sub.duplicated(KEY).any():
        probs.append("duplicate forecasts for the same method, indicator, state, origin and horizon")
    q = sub[QCOLS].to_numpy(float)
    if np.isnan(q).any():
        probs.append("missing quantile values")
    elif (np.diff(q, axis=1) < -1e-9).any():
        probs.append("quantiles must not decrease")
    if (sub[QCOLS + ["point"]] < 0).any().any():
        probs.append("negative values")
    return probs


def score(sub, truth=None):
    """Score forecasts. Returns one row per forecast with its errors and scores."""
    truth = load_truth() if truth is None else truth
    d = sub.merge(truth[["fips", "geography", "indicator", "year", "cases"]].rename(columns={"year": "target_year"}),
                  on=["fips", "indicator", "target_year"], how="inner")
    d = d[d.target_year.isin(TARGET_YEARS)].copy()
    y = d.cases.to_numpy(float)
    q = d[QCOLS].to_numpy(float)
    qs = np.array(QUANTILES)
    # pinball (quantile) loss averaged over quantiles; WIS = 2 x mean pinball loss
    pin = np.maximum(qs * (y[:, None] - q), (qs - 1) * (y[:, None] - q))
    d["wis"] = 2 * pin.mean(axis=1)
    d["abs_error"] = (d.point - d.cases).abs()
    d["ape"] = np.where(d.cases > 0, d.abs_error / d.cases * 100, np.nan)
    d["pct_error"] = np.where(d.cases > 0, (d.point - d.cases) / d.cases * 100, np.nan)
    d["in50"] = (y >= d["q0.25"]) & (y <= d["q0.75"])
    d["in95"] = (y >= d["q0.025"]) & (y <= d["q0.975"])
    d["period"] = d.target_year.map({yr: p for p, yrs in PERIODS.items() for yr in yrs})
    return d


def summarise(sc, by=("method", "indicator", "period", "horizon"), reference="persistence"):
    """Summary table. relative_wis = geometric mean over states of (method WIS / reference WIS)."""
    by = list(by)
    g = sc.groupby(by)
    out = g.agg(n=("wis", "size"), mape=("ape", "mean"), mdape=("ape", "median"),
                median_pct_error=("pct_error", "median"), coverage50=("in50", "mean"),
                coverage95=("in95", "mean"), mean_wis=("wis", "mean")).reset_index()
    out[["coverage50", "coverage95"]] *= 100
    if reference in set(sc.method):
        st = sc.groupby(by + ["fips"]).wis.mean().reset_index()
        others = [c for c in by if c != "method"]
        ref = st[st.method == reference].drop(columns="method").rename(columns={"wis": "ref"})
        st = st.merge(ref, on=others + ["fips"])
        st = st[(st.ref > 0) & (st.wis > 0)]
        st["lr"] = np.log(st.wis / st.ref)
        rel = st.groupby(by).lr.mean().apply(np.exp).rename("relative_wis").reset_index()
        out = out.merge(rel, on=by, how="left")
    return out.round(3)
