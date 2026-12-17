"""
scoring.py - Shared definitions and scoring rules for the forecast benchmark.

Plain-language summary: this file holds the fixed rules of the benchmark (which
states, indicators, years and horizons are scored, which quantiles a forecast
must give) and the functions that check and score a forecast file against what
was reported. It is used by the other scripts and by anyone scoring their own
forecasts.
"""
import hashlib
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]          # repository root
BENCH = ROOT / "benchmark"
# The reported values used for scoring: a copy of the panel's wide table, version 1.1.0,
# bundled here so that forecasts can be scored from the benchmark release alone.
PANEL = BENCH / "data/panel_totals_wide.csv"
PANEL_SHA256 = "957f90032a0cd1f5c419ba1b12d869c340844fe1b82d87ac39d9e0de95c6b416"
PANEL_VERSION = "1.1.0"
PANEL_DOI = "10.5281/zenodo.25342115"

INDICATORS = ["chlamydia", "ps_syphilis", "early_syphilis", "congenital_syphilis"]
HORIZONS = [1, 2, 3]
FIRST_ORIGIN = 2004               # earliest year with 5 years of history (2000-2004)
TARGET_YEARS = range(2010, 2024)  # scored target years in this version
PERIODS = {"2010-2019": range(2010, 2020), "2020-2021": range(2020, 2022), "2022-2023": range(2022, 2024)}
QUANTILES = [0.01, 0.025, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
             0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.975, 0.99]
QCOLS = [f"q{q:g}" for q in QUANTILES]
KEY = ["method", "indicator", "fips", "origin_year", "horizon"]
MATCH = ["indicator", "fips", "origin_year", "horizon", "target_year"]   # one forecast cell
REFERENCE_METHODS = ["persistence", "mean5", "linear5", "loglinear5", "combination", "damped"]
STATE_FIPS = {f"{i:02d}" for i in [1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23,
                                     24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41,
                                     42, 44, 45, 46, 47, 48, 49, 50, 51, 53, 54, 55, 56]}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_truth(path=None):
    """Reported annual cases for the 50 states and DC, long format.

    With no path, reads the bundled panel copy and stops if it is not the exact
    file this version was built on. A different panel file (for example a later
    panel version, to score archived forecasts for later years) can be given
    explicitly; its fingerprint is then printed so that it can be reported.
    """
    if path is None:
        path = PANEL
        if sha256(path) != PANEL_SHA256:
            raise SystemExit(f"{path} is not panel version {PANEL_VERSION} (SHA-256 mismatch). "
                             "Restore the file or pass --panel explicitly.")
    else:
        print(f"using panel file {path} (SHA-256 {sha256(path)})")
    p = pd.read_csv(path, dtype={"fips": str})
    p["fips"] = p.fips.str.zfill(2)
    p = p[p.level == "state"]
    t = p.melt(id_vars=["fips", "geography", "year"], value_vars=[f"{i}_cases" for i in INDICATORS],
               var_name="indicator", value_name="cases")
    t["indicator"] = t.indicator.str.replace("_cases", "", regex=False)
    return t.dropna(subset=["cases"]).astype({"cases": float}).reset_index(drop=True)


def validate(sub, allow_reference_names=False):
    """Check a forecast file against the required format. Returns a list of problems."""
    probs = []
    need = KEY + ["target_year", "point"] + QCOLS
    miss = [c for c in need if c not in sub.columns]
    if miss:
        return [f"missing columns: {miss}"]
    if sub.method.isna().any() or sub.method.astype(str).str.contains(r"\s").any():
        probs.append("method names must be present and contain no spaces")
    if not allow_reference_names:
        used = sorted(set(sub.method.astype(str)) & set(REFERENCE_METHODS))
        if used:
            probs.append(f"method names {used} are reserved for the reference methods; rename your methods")
    if not sub.indicator.isin(INDICATORS).all():
        probs.append("unknown indicator values")
    bad_fips = sorted(set(sub.fips.astype(str)) - STATE_FIPS)
    if bad_fips:
        probs.append(f"unknown state FIPS codes: {bad_fips[:10]}")
    for c in ["origin_year", "horizon", "target_year"]:
        v = pd.to_numeric(sub[c], errors="coerce")
        if v.isna().any() or (v != np.round(v)).any():
            probs.append(f"{c} must be a whole number in every row")
    if not sub.horizon.isin(HORIZONS).all():
        probs.append("horizon must be 1, 2 or 3")
    if (pd.to_numeric(sub.origin_year, errors="coerce") < FIRST_ORIGIN - 4).any():
        probs.append("origin_year before 2000")
    if not (sub.target_year == sub.origin_year + sub.horizon).all():
        probs.append("target_year must equal origin_year + horizon")
    if sub.duplicated(KEY).any():
        probs.append("duplicate forecasts for the same method, indicator, state, origin and horizon")
    v = sub[["point"] + QCOLS].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    if np.isnan(v).any():
        probs.append("missing or non-numeric point forecast or quantile values")
    elif not np.isfinite(v).all():
        probs.append("infinite point forecast or quantile values")
    else:
        if (np.diff(v[:, 1:], axis=1) < -1e-9).any():
            probs.append("quantiles must not decrease")
        if (v < 0).any():
            probs.append("negative values")
    return probs


def score(sub, truth=None, target_years=TARGET_YEARS):
    """Score forecasts. Returns (scored, excluded): one row per scored forecast with its
    errors and scores, and the forecasts that could not be scored with the reason."""
    truth = load_truth() if truth is None else truth
    tr = truth[["fips", "geography", "indicator", "year", "cases"]].rename(columns={"year": "target_year"})
    d = sub.merge(tr, on=["fips", "indicator", "target_year"], how="left")
    in_years = d.target_year.isin(list(target_years))
    has_obs = d.cases.notna()
    excluded = d[~(in_years & has_obs)][KEY + ["target_year"]].copy()
    excluded["reason"] = np.where(~in_years[~(in_years & has_obs)], "target year not scored in this version",
                                  "no reported value for this state, indicator and year")
    d = d[in_years & has_obs].copy()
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
    yrs = list(target_years)
    other = f"{min(yrs)}-{max(yrs)}" if yrs else ""
    d["period"] = d.target_year.map({yr: p for p, ys in PERIODS.items() for yr in ys}).fillna(other)
    return d, excluded


def summarise(sc, by=("method", "indicator", "period", "horizon"), reference="persistence"):
    """Summary table.

    relative_wis: each forecast is paired with the reference forecast for the same cell
    (indicator, state, origin, horizon, target year). For every indicator and state, the
    method's mean WIS is divided by the reference's mean WIS on exactly those paired cells,
    and relative_wis is the geometric mean of these ratios over states and indicators, so
    each indicator and each state counts equally.
    relative_wis_pooled (only when indicators are pooled): the version 1.0.0 summary, in
    which WIS is first averaged over indicators within each state. Because WIS is on the
    scale of the counts, chlamydia dominates it.
    """
    by = list(by)
    g = sc.groupby(by)
    out = g.agg(n=("wis", "size"), n_pct=("ape", "count"), mape=("ape", "mean"), mdape=("ape", "median"),
                mdpe=("pct_error", "median"), coverage50=("in50", "mean"),
                coverage95=("in95", "mean"), mean_wis=("wis", "mean")).reset_index()
    out[["coverage50", "coverage95"]] *= 100
    if reference in set(sc.method):
        ref = sc[sc.method == reference][MATCH + ["wis"]].rename(columns={"wis": "ref_wis"})
        m = sc.merge(ref, on=MATCH, how="inner")
        cells = by + (["indicator"] if "indicator" not in by else []) + ["fips"]
        cw = m.groupby(cells).agg(wis=("wis", "mean"), ref=("ref_wis", "mean")).reset_index()
        ok = (cw.ref > 0) & (cw.wis > 0)
        cw["lr"] = np.where(ok, np.log(cw.wis.where(ok) / cw.ref.where(ok)), np.nan)
        rel = cw.groupby(by).agg(relative_wis=("lr", "mean"), n_ratio_cells=("lr", "count"),
                                 n_ratio_dropped=("lr", lambda x: int(x.isna().sum())))
        rel["relative_wis"] = np.exp(rel.relative_wis)
        out = out.merge(rel.reset_index(), on=by, how="left")
        if "indicator" not in by:
            st = m.groupby(by + ["fips"]).agg(wis=("wis", "mean"), ref=("ref_wis", "mean")).reset_index()
            st = st[(st.ref > 0) & (st.wis > 0)]
            st["lr"] = np.log(st.wis / st.ref)
            pooled = st.groupby(by).lr.mean().apply(np.exp).rename("relative_wis_pooled").reset_index()
            out = out.merge(pooled, on=by, how="left")
    return out.round(3)
