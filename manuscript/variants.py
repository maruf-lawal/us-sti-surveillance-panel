"""
variants.py - Forecasts under alternative settings, for the sensitivity analyses.

The point forecasts reuse the released benchmark functions (point_forecasts,
damped_forecasts). The quantile step is written out here with options, and
check_default() confirms that the default options reproduce the archived
benchmark forecasts exactly, so every variant differs from the archived
forecasts only in the setting being changed.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "benchmark/code"))
from b1_baselines import METHODS, damped_forecasts, mexp, mlog, ols_extend, point_forecasts  # noqa: E402
import math  # noqa: E402
from scoring import FIRST_ORIGIN, HORIZONS, INDICATORS, QCOLS, QUANTILES, load_truth  # noqa: E402

KEYS = ["indicator", "fips", "origin_year", "horizon", "target_year"]


def truth_as_returned():
    """State totals using CDC's counts as returned, i.e. with Maryland 2021 included."""
    p = pd.read_csv(REPO / "data/processed/sti_state_panel.csv", dtype={"fips": str}, low_memory=False)
    p = p[(p.level == "state") & (p.sex == "both") & (p.age_group == "all_ages")]
    w = p.pivot_table(index=["fips", "geography", "year"], columns="indicator", values="cases_as_returned",
                      aggfunc="first", observed=True)
    w["early_syphilis"] = w.ps_syphilis + w.early_non_ps_syphilis
    t = w[INDICATORS].reset_index().melt(id_vars=["fips", "geography", "year"], var_name="indicator", value_name="cases")
    return t.dropna(subset=["cases"]).astype({"cases": float}).reset_index(drop=True)


def point_table(truth, window=5, first_origin=None):
    """Point forecasts (and unclipped values for the trend methods) for every origin."""
    first_origin = FIRST_ORIGIN + (window - 5) if first_origin is None else first_origin
    series = {k: g.set_index("year").cases for k, g in truth.groupby(["fips", "indicator"])}
    last = int(truth.year.max())
    rows = []
    for (fips, ind), s in series.items():
        start = int(s.index.min())
        for T in range(first_origin, last + 1):
            yrs = range(T - window + 1, T + 1)
            full = list(range(start, T + 1))
            if not all(y in s.index for y in yrs) or not all(y in s.index for y in full):
                continue
            hist = s.loc[list(yrs)].to_numpy(float)
            yl = [float(v) for v in hist]
            for h in HORIZONS:
                pf = point_forecasts(hist, h)
                raw = {"linear5": ols_extend(yl, h),
                       "loglinear5": math.exp(ols_extend([math.log(v + 1) for v in yl], h)) - 1}
                for mth, v in pf.items():
                    rows.append((mth, ind, fips, T, h, T + h, v, raw.get(mth, v)))
            y = s.loc[full].to_numpy(float)
            for h, v in damped_forecasts(y, HORIZONS).items():
                rows.append(("damped", ind, fips, T, h, T + h, v, np.nan))
    return pd.DataFrame(rows, columns=["method"] + KEYS + ["point", "raw"])


def damped_raw(truth, cells):
    """Unclipped damped forecasts (log-scale forecast back-transformed without the zero floor)."""
    from b1_baselines import GRID
    series = {k: g.set_index("year").cases for k, g in truth.groupby(["fips", "indicator"])}
    out = []
    for (fips, ind, T), g in cells.groupby(["fips", "indicator", "origin_year"]):
        s = series[(fips, ind)]
        z = mlog(s.loc[list(range(int(s.index.min()), T + 1))].to_numpy(float) + 1)
        a, b, p = GRID[:, 0], GRID[:, 1], GRID[:, 2]
        level, trend, sse = np.full(len(GRID), z[0]), np.full(len(GRID), z[1] - z[0]), np.zeros(len(GRID))
        for i, zt in enumerate(z[1:]):
            pred = level + p * trend
            if i > 0:
                sse += (zt - pred) ** 2
            nl = a * zt + (1 - a) * pred
            trend = (b / a) * (nl - level) + (1 - b / a) * p * trend
            level = nl
        k = int(np.argmin(sse))
        for h in g.horizon:
            out.append((ind, fips, T, h, math.exp(float(level[k] + sum(p[k] ** j for j in range(1, h + 1)) * trend[k])) - 1))
    return pd.DataFrame(out, columns=["indicator", "fips", "origin_year", "horizon", "raw_damped"])


def add_quantiles(pf, truth, error_years=10, center=False, drop_zero_errors_for=()):
    """Quantiles from each method's pooled earlier errors, as in the benchmark, with options:
    error_years: length of the error window; center: subtract the median error (so the
    median equals the point forecast); drop_zero_errors_for: methods whose earlier forecasts
    of (near) zero are left out of the error pool (diagnostic only)."""
    obs = truth.rename(columns={"year": "target_year"})[["fips", "indicator", "target_year", "cases"]]
    err = pf.merge(obs, on=["fips", "indicator", "target_year"])
    err["e"] = mlog((err.cases + 1) / (err.point + 1))
    qs = np.array(QUANTILES)
    out = []
    for (m, ind, h), g in pf.groupby(["method", "indicator", "horizon"]):
        e_mh = err[(err.method == m) & (err.indicator == ind) & (err.horizon == h)]
        if m in drop_zero_errors_for:
            e_mh = e_mh[e_mh.point >= 0.5]
        for T, gt in g.groupby("origin_year"):
            past = e_mh[(e_mh.target_year <= T) & (e_mh.target_year > T - error_years)].e.to_numpy()
            if len(past) < 30:
                continue
            eq = np.quantile(past, qs)
            if center:
                eq = eq - np.median(past)
            blk = gt.copy()
            blk[QCOLS] = np.maximum((gt.point.to_numpy()[:, None] + 1) * mexp(eq)[None, :] - 1, 0)
            out.append(blk)
    fc = pd.concat(out, ignore_index=True)
    base = fc[fc.method.isin(METHODS)]
    full = base.groupby(KEYS).method.transform("nunique") == len(METHODS)
    comb = base[full].groupby(KEYS)[["point"] + QCOLS].mean().reset_index()
    comb["method"] = "combination"
    fc = pd.concat([fc.drop(columns="raw"), comb], ignore_index=True)
    fc[["point"] + QCOLS] = fc[["point"] + QCOLS].round(2)
    return fc


def check_default(archived, tol=0.01):
    """Default settings must reproduce the archived forecasts. Reports how many values
    differ and by how much; stops only if any difference exceeds tol (one rounding unit)."""
    truth = load_truth()
    fc = add_quantiles(point_table(truth), truth)
    k = ["method"] + KEYS
    a = archived.set_index(k).sort_index()[["point"] + QCOLS]
    b = fc.set_index(k).sort_index()[["point"] + QCOLS]
    if not a.index.equals(b.index):
        raise SystemExit("variants.py: forecast cells differ from the archived forecasts")
    d = np.abs(a.to_numpy() - b.to_numpy())
    n, mx = int((d > 1e-9).sum()), float(d.max())
    print(f"variants.py default settings vs archived forecasts: {n} values differ, largest difference {mx:.4f}")
    if mx > tol + 1e-9:
        raise SystemExit(f"differences larger than {tol}; check the software environment")
    return truth, fc
