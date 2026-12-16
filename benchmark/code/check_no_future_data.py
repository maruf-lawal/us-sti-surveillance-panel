#!/usr/bin/env python3
"""
check_no_future_data.py - Test that forecasts use no information from after their origin.

Plain-language summary: multiplies every reported value after a cut-off year
(default 2014) by 3.7, regenerates all forecasts, and checks that every forecast
with an origin up to the cut-off, including all 23 quantiles, is unchanged. Any
use of later data would change at least some of them.
"""
import argparse

import numpy as np

from b1_baselines import make_forecasts
from scoring import QCOLS, load_truth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cutoff", type=int, default=2014)
    ap.add_argument("--factor", type=float, default=3.7)
    a = ap.parse_args()
    truth = load_truth()
    base = make_forecasts(truth)
    t2 = truth.copy()
    t2.loc[t2.year > a.cutoff, "cases"] *= a.factor
    alt = make_forecasts(t2)
    k = ["method", "indicator", "fips", "origin_year", "horizon"]
    b = base[base.origin_year <= a.cutoff].set_index(k).sort_index()
    c = alt[alt.origin_year <= a.cutoff].set_index(k).sort_index()
    same_index = b.index.equals(c.index)
    same_vals = same_index and np.array_equal(b[["point"] + QCOLS].to_numpy(), c[["point"] + QCOLS].to_numpy())
    later_changed = int((base[base.origin_year > a.cutoff].set_index(k)[["point"] + QCOLS] !=
                         alt[alt.origin_year > a.cutoff].set_index(k)[["point"] + QCOLS]).any(axis=1).sum())
    print(f"forecasts with origin <= {a.cutoff}: {len(b):,}; unchanged: {same_vals}")
    print(f"(forecasts with later origins that changed, as expected: {later_changed:,})")
    raise SystemExit(0 if same_vals else 1)


if __name__ == "__main__":
    main()
