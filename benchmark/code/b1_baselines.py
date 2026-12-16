#!/usr/bin/env python3
"""
b1_baselines.py - Make the baseline forecasts.

Plain-language summary: for every state, indicator and forecast origin (the
latest year of data used) from 2004 to 2023, this script forecasts reported
cases one, two and three years ahead using only the years up to the origin.
It uses six simple, standard methods:

  persistence    next years equal the latest year
  mean5          average of the latest five years
  linear5        straight line through the latest five years
  loglinear5     constant percentage change fitted to the latest five years
  combination    equal-weight average of the four methods above
  damped         damped-trend exponential smoothing of log(cases + 1), using
                 every year from 2000 up to the origin. Not part of the
                 combination.

Each forecast also gives 23 quantiles. They come from the method's own past
errors: for an origin T, the spread of that method's earlier errors at the
same horizon, pooled across states, using only errors whose target year is T
or earlier (at most the latest 10 target years). Quantiles are made only once
at least 30 earlier errors exist, so the first origins are 2005 (one year
ahead), 2006 (two) and 2007 (three). No information from after the origin is
used anywhere (benchmark/code/check_no_future_data.py tests this).

Missing years: a forecast is made only if every year it needs is present. A
value missing from the panel (for example Maryland 2021, which CDC flags as
suppressed) therefore removes that state's forecasts from every origin whose
history includes the year, for every method, and the year is neither scored
nor used as an error.

Released forecasts are frozen. If benchmark/forecasts/baseline_forecasts.csv
exists, it is never overwritten: the forecasts are regenerated into
benchmark/forecasts/regenerated/ and compared with the archived file's
fingerprint in benchmark/forecasts/MANIFEST.txt. Use --new-release only when
making a new benchmark version.
"""
import argparse
import datetime
import math
import numpy as np
import pandas as pd

from scoring import BENCH, FIRST_ORIGIN, HORIZONS, INDICATORS, QCOLS, QUANTILES, load_truth, sha256

WINDOW = 5
ERROR_YEARS = 10
METHODS = ["persistence", "mean5", "linear5", "loglinear5"]


# log and exp are taken with Python's math module (the platform C library) rather than
# NumPy's vectorized versions, whose last digit can depend on the processor.
_LOG = np.frompyfunc(math.log, 1, 1)
_EXP = np.frompyfunc(math.exp, 1, 1)


def mlog(a):
    return _LOG(np.asarray(a, dtype=float)).astype(float)


def mexp(a):
    return _EXP(np.asarray(a, dtype=float)).astype(float)


def ols_extend(y, h):
    """Least-squares straight line through y[0..n-1] (at x = 0..n-1), evaluated at x = n-1+h.

    Written out with the closed-form formula in plain Python arithmetic, to reduce
    numerical differences across computing environments (library fitting routines can differ in the
    last digit between installations)."""
    n = len(y)
    xbar = (n - 1) / 2
    ybar = sum(y) / n
    sxx = sum((i - xbar) ** 2 for i in range(n))
    slope = sum((i - xbar) * (y[i] - ybar) for i in range(n)) / sxx
    return ybar + slope * (n - 1 + h - xbar)


def point_forecasts(hist, h):
    """hist: cases for the latest WINDOW years (oldest first). Returns {method: forecast}."""
    y = [float(v) for v in hist]
    lin = ols_extend(y, h)
    loglin = math.exp(ols_extend([math.log(v + 1) for v in y], h)) - 1
    return {"persistence": y[-1], "mean5": sum(y) / len(y), "linear5": max(lin, 0.0), "loglinear5": max(loglin, 0.0)}


# Damped trend: Holt's linear method with a damped trend, applied to log(y + 1).
# The smoothing weights (alpha for the level, beta for the trend) and the damping
# factor phi are chosen separately for each state, indicator and origin from a fixed
# grid of 270 combinations, to minimise one-step squared errors on the log scale over
# the years up to the origin. The grid and starting rule are fixed, not tuned to the
# scored years.
ALPHAS = np.round(np.arange(0.1, 0.91, 0.1), 2)
BETAS = np.array([0.05, 0.1, 0.2, 0.3, 0.4, 0.5])
PHIS = np.array([0.80, 0.85, 0.90, 0.95, 0.98])
# GRID holds (level weight, level weight x trend weight, phi); the trend update uses the trend weight itself
GRID = np.array([(a, b * a, p) for a in ALPHAS for b in BETAS for p in PHIS])


def damped_forecasts(y, horizons):
    """y: reported cases up to the origin (oldest first). Returns {h: forecast}.

    The level starts at the first value and the trend at the first change. The fit
    criterion sums squared one-step errors from the third year on: the second year's
    error is left out because the starting trend is built from that year.
    """
    z = mlog(y + 1.0)
    a, b, p = GRID[:, 0], GRID[:, 1], GRID[:, 2]
    level = np.full(len(GRID), z[0])
    trend = np.full(len(GRID), z[1] - z[0])
    sse = np.zeros(len(GRID))
    for i, zt in enumerate(z[1:]):
        pred = level + p * trend
        if i > 0:
            sse += (zt - pred) ** 2
        new_level = a * zt + (1 - a) * pred
        trend = (b / a) * (new_level - level) + (1 - b / a) * p * trend
        level = new_level
    k = int(np.argmin(sse))
    out = {}
    for h in horizons:
        damp = sum(p[k] ** i for i in range(1, h + 1))
        out[h] = max(math.exp(float(level[k] + damp * trend[k])) - 1, 0.0)
    return out


def make_forecasts(truth, window=WINDOW, error_years=ERROR_YEARS, last_origin=None):
    """All baseline forecasts with quantiles. truth: output of load_truth()."""
    series = {k: g.set_index("year").cases for k, g in truth.groupby(["fips", "indicator"])}
    last_year = int(truth.year.max()) if last_origin is None else last_origin

    # 1. point forecasts for every origin
    rows = []
    for (fips, ind), s in series.items():
        start = int(s.index.min())
        for T in range(FIRST_ORIGIN, last_year + 1):
            yrs = range(T - window + 1, T + 1)
            if not all(y in s.index for y in yrs):
                continue
            full_yrs = list(range(start, T + 1))
            if not all(y in s.index for y in full_yrs):
                continue          # same sample for every method: damped needs the full history
            hist = s.loc[list(yrs)].to_numpy(float)
            for h in HORIZONS:
                for m, v in point_forecasts(hist, h).items():
                    rows.append((m, ind, fips, T, h, T + h, v))
            for h, v in damped_forecasts(s.loc[full_yrs].to_numpy(float), HORIZONS).items():
                rows.append(("damped", ind, fips, T, h, T + h, v))
    pf = pd.DataFrame(rows, columns=["method", "indicator", "fips", "origin_year", "horizon", "target_year", "point"])

    # 2. past errors on the log scale: log((y+1)/(forecast+1))
    obs = truth.rename(columns={"year": "target_year"})[["fips", "indicator", "target_year", "cases"]]
    err = pf.merge(obs, on=["fips", "indicator", "target_year"])
    err["e"] = mlog((err.cases + 1) / (err.point + 1))

    # 3. quantiles from each method's earlier errors (target year <= origin year)
    qs = np.array(QUANTILES)
    out = []
    for (m, ind, h), g in pf.groupby(["method", "indicator", "horizon"]):
        e_mh = err[(err.method == m) & (err.indicator == ind) & (err.horizon == h)]
        for T, gt in g.groupby("origin_year"):
            past = e_mh[(e_mh.target_year <= T) & (e_mh.target_year > T - error_years)].e.to_numpy()
            if len(past) < 30:          # not enough earlier errors to form a range
                continue
            eq = np.quantile(past, qs)  # linear interpolation (NumPy default)
            qv = np.maximum((gt.point.to_numpy()[:, None] + 1) * mexp(eq)[None, :] - 1, 0)
            blk = gt.copy()
            blk[QCOLS] = qv
            blk["n_errors"] = len(past)
            out.append(blk)
    fc = pd.concat(out, ignore_index=True)

    # 4. combination: average of the four methods' points and quantiles
    keys = ["indicator", "fips", "origin_year", "horizon", "target_year"]
    base = fc[fc.method.isin(METHODS)]
    full = base.groupby(keys).method.transform("nunique") == len(METHODS)
    comb = base[full].groupby(keys)[["point"] + QCOLS].mean().reset_index()
    assert (np.diff(comb[QCOLS].to_numpy(), axis=1) >= -1e-9).all(), "combination quantiles out of order"
    comb["method"] = "combination"
    comb["n_errors"] = np.nan
    fc = pd.concat([fc, comb[fc.columns]], ignore_index=True)
    fc = fc.sort_values(["method", "indicator", "fips", "origin_year", "horizon"]).reset_index(drop=True)
    fc[["point"] + QCOLS] = fc[["point"] + QCOLS].round(2)
    return fc


FC_DIR = BENCH / "forecasts"
FROZEN = FC_DIR / "baseline_forecasts.csv"
MANIFEST = FC_DIR / "MANIFEST.txt"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new-release", action="store_true",
                    help="overwrite the archived forecasts (only when making a new benchmark version)")
    a = ap.parse_args()
    fc = make_forecasts(load_truth())
    cols = ["method", "indicator", "fips", "origin_year", "horizon", "target_year", "point"] + QCOLS
    print(len(fc), "forecasts;", fc.method.value_counts().to_dict())
    print("origins", fc.origin_year.min(), "-", fc.origin_year.max(),
          "; pooled errors per quantile set:", int(fc.n_errors.min()), "-", int(fc.n_errors.max()))
    FC_DIR.mkdir(parents=True, exist_ok=True)
    if FROZEN.exists() and not a.new_release:
        rg = FC_DIR / "regenerated"
        rg.mkdir(exist_ok=True)
        fc[cols].to_csv(rg / "baseline_forecasts.csv", index=False)
        want = MANIFEST.read_text().split("sha256:")[1].split()[0] if MANIFEST.exists() else sha256(FROZEN)
        got = sha256(rg / "baseline_forecasts.csv")
        print("regenerated forecasts", "REPRODUCE the archived file exactly" if got == want else
              "DIFFER from the archived file (archived file left unchanged)", f"[{got[:12]}]")
        return
    fc[cols].to_csv(FROZEN, index=False)
    MANIFEST.write_text(
        "Archived baseline forecasts. Do not edit; a new benchmark version must make a new file.\n"
        f"file: baseline_forecasts.csv\nsha256:{sha256(FROZEN)}\n"
        f"generated: {datetime.date.today().isoformat()}\n"
        f"forecasts: {len(fc)}; origins {fc.origin_year.min()}-{fc.origin_year.max()}\n"
        "Forecasts with target years after the last year in the panel (2024 onward) were made before any\n"
        "state-level counts for those years were in the panel used here.\n")
    print("wrote", FROZEN, "and", MANIFEST)


if __name__ == "__main__":
    main()
