#!/usr/bin/env python3
"""
b1_baselines.py - Make the baseline forecasts.

Plain-language summary: for every state, infection and forecast year
(the "origin") up to 2022, this script forecasts reported cases one, two and three years
ahead using only the years up to that forecast year. It uses five simple,
standard methods:

  persistence    next years equal the latest year
  mean5          average of the latest five years
  linear5        straight line through the latest five years
  loglinear5     constant percentage change fitted to the latest five years
  combination    equal-weight average of the four methods above

Each forecast also gives 23 quantiles (a forecast range). The ranges come from
the method's own past errors: for a forecast made in year T, the spread of
that method's earlier errors at the same horizon, pooled across states, using
only errors whose target year is T or earlier (at most the latest 10 years).
A range is only made once at least 30 earlier errors exist, so the first
origins are 2005 (one year ahead), 2006 (two) and 2007 (three).
No information from after the forecast year is used anywhere.
Output: benchmark/forecasts/baseline_forecasts.csv
"""
import numpy as np
import pandas as pd

from scoring import BENCH, FIRST_ORIGIN, HORIZONS, INDICATORS, QCOLS, QUANTILES, load_truth

WINDOW = 5
ERROR_YEARS = 10
METHODS = ["persistence", "mean5", "linear5", "loglinear5"]


def point_forecasts(hist, h):
    """hist: cases for the latest WINDOW years (oldest first). Returns {method: forecast}."""
    x = np.arange(len(hist))
    xt = len(hist) - 1 + h
    lin = np.polyval(np.polyfit(x, hist, 1), xt)
    loglin = np.exp(np.polyval(np.polyfit(x, np.log(hist + 1), 1), xt)) - 1
    return {"persistence": hist[-1], "mean5": hist.mean(), "linear5": max(lin, 0.0), "loglinear5": max(loglin, 0.0)}


def main():
    truth = load_truth()
    series = {k: g.set_index("year").cases for k, g in truth.groupby(["fips", "indicator"])}
    last_year = int(truth.year.max())

    # 1. point forecasts for every origin
    rows = []
    for (fips, ind), s in series.items():
        for T in range(FIRST_ORIGIN, last_year):
            yrs = range(T - WINDOW + 1, T + 1)
            if not all(y in s.index for y in yrs):
                continue
            hist = s.loc[list(yrs)].to_numpy(float)
            for h in HORIZONS:
                for m, v in point_forecasts(hist, h).items():
                    rows.append((m, ind, fips, T, h, T + h, v))
    pf = pd.DataFrame(rows, columns=["method", "indicator", "fips", "origin_year", "horizon", "target_year", "point"])

    # 2. past errors on the log scale: log((y+1)/(forecast+1))
    obs = truth.rename(columns={"year": "target_year"})[["fips", "indicator", "target_year", "cases"]]
    err = pf.merge(obs, on=["fips", "indicator", "target_year"])
    err["e"] = np.log((err.cases + 1) / (err.point + 1))

    # 3. quantiles from each method's earlier errors (target year <= origin year)
    qs = np.array(QUANTILES)
    out = []
    for (m, ind, h), g in pf.groupby(["method", "indicator", "horizon"]):
        e_mh = err[(err.method == m) & (err.indicator == ind) & (err.horizon == h)]
        for T, gt in g.groupby("origin_year"):
            past = e_mh[(e_mh.target_year <= T) & (e_mh.target_year > T - ERROR_YEARS)].e.to_numpy()
            if len(past) < 30:          # not enough earlier errors to form a range
                continue
            eq = np.quantile(past, qs)
            qv = np.maximum((gt.point.to_numpy()[:, None] + 1) * np.exp(eq[None, :]) - 1, 0)
            blk = gt.copy()
            blk[QCOLS] = qv
            out.append(blk)
    fc = pd.concat(out, ignore_index=True)

    # 4. combination: average of the four methods' points and quantiles
    keys = ["indicator", "fips", "origin_year", "horizon", "target_year"]
    base = fc[fc.method.isin(METHODS)]
    full = base.groupby(keys).method.transform("nunique") == len(METHODS)
    comb = base[full].groupby(keys)[["point"] + QCOLS].mean().reset_index()
    comb["method"] = "combination"
    comb[QCOLS] = np.sort(comb[QCOLS].to_numpy(), axis=1)
    fc = pd.concat([fc, comb[fc.columns]], ignore_index=True)

    fc = fc.sort_values(["method", "indicator", "fips", "origin_year", "horizon"])
    fc[["point"] + QCOLS] = fc[["point"] + QCOLS].round(2)
    (BENCH / "forecasts").mkdir(parents=True, exist_ok=True)
    fc.to_csv(BENCH / "forecasts/baseline_forecasts.csv", index=False)
    print(len(fc), "forecasts;", fc.method.value_counts().to_dict())
    print("origins", fc.origin_year.min(), "-", fc.origin_year.max())


if __name__ == "__main__":
    main()
