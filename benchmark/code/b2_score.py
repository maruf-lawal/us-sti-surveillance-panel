#!/usr/bin/env python3
"""
b2_score.py - Score forecasts against reported cases.

Plain-language summary: scores the archived baseline forecasts (default) or any
forecast file in the same format, and writes the results to a folder. To score
your own forecasts:

    python benchmark/code/b2_score.py --forecasts my_forecasts.csv --out my_results

The file is checked against the required format first (see
benchmark/docs/SUBMISSION_FORMAT.md). Every submitted forecast is paired with
the archived persistence forecast for the same indicator, state, origin and
horizon, and each method's relative WIS is computed on exactly its own paired
forecasts, so methods covering different cells are each compared fairly.
Forecasts that cannot be scored are listed with the reason.

To score the archived forecasts for later target years once a later panel
version is available:

    python benchmark/code/b2_score.py --panel later_panel_totals_wide.csv \
        --target-years 2024-2026 --out results_later
"""
import argparse
import pathlib

import pandas as pd

from scoring import (BENCH, KEY, MATCH, REFERENCE_METHODS, TARGET_YEARS, load_truth, score,
                     summarise, validate)

ARCHIVED = BENCH / "forecasts/baseline_forecasts.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--forecasts", default=str(ARCHIVED))
    ap.add_argument("--out", default=str(BENCH / "results"))
    ap.add_argument("--panel", default=None, help="panel wide table to score against (default: bundled v1.1.0)")
    ap.add_argument("--target-years", default=None, help="e.g. 2024-2026 (default: 2010-2023)")
    a = ap.parse_args()
    years = TARGET_YEARS
    if a.target_years:
        lo, hi = (int(x) for x in a.target_years.split("-"))
        years = range(lo, hi + 1)

    is_archived = pathlib.Path(a.forecasts).resolve() == ARCHIVED.resolve()
    sub = pd.read_csv(a.forecasts, dtype={"fips": str})
    sub["fips"] = sub.fips.str.zfill(2)
    probs = validate(sub, allow_reference_names=is_archived)
    if probs:
        raise SystemExit("Forecast file has problems:\n  - " + "\n  - ".join(probs))
    n_sub = len(sub)

    if not is_archived:
        # pair every submitted forecast with the archived persistence forecast for the same cell
        base = pd.read_csv(ARCHIVED, dtype={"fips": str})
        pers = base[base.method == "persistence"].merge(sub[MATCH].drop_duplicates(), on=MATCH)
        sub = pd.concat([sub, pers], ignore_index=True)

    truth = load_truth(a.panel)
    sc, excl = score(sub, truth, years)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    if is_archived and a.target_years is None:
        cov = sc.groupby(MATCH).method.nunique()
        assert (cov == len(REFERENCE_METHODS)).all(), "reference methods do not cover the same cells"

    mine = sc if is_archived else sc[sc.method != "persistence"]
    excl_mine = excl if is_archived else excl[excl.method != "persistence"]
    print(f"forecasts submitted {n_sub:,}; scored {len(mine):,}; not scored {len(excl_mine):,}")
    if len(excl_mine):
        print(excl_mine.reason.value_counts().to_string())
        excl_mine.to_csv(out / "not_scored.csv", index=False)
    if len(mine) == 0:
        raise SystemExit("No forecasts could be scored (see the reasons above and not_scored.csv).")
    if not is_archived:
        unpaired = mine.merge(sc[sc.method == "persistence"][MATCH], on=MATCH, how="left", indicator=True)
        n_unp = int((unpaired._merge == "left_only").sum())
        if n_unp:
            print(f"{n_unp:,} scored forecasts have no archived persistence forecast for the same cell; "
                  "they are scored but not included in relative WIS")

    cols = KEY + ["geography", "target_year", "period", "point"] + [c for c in sc.columns if c.startswith("q")] + \
        ["cases", "abs_error", "ape", "pct_error", "in50", "in95", "wis"]
    sc[cols].round(3).to_csv(out / "scores_by_forecast.csv", index=False)
    summarise(sc, by=("method", "indicator", "period", "horizon")).to_csv(out / "summary_by_indicator_period_horizon.csv", index=False)
    summarise(sc, by=("method", "indicator", "period")).to_csv(out / "summary_by_indicator_period.csv", index=False)
    pp = summarise(sc, by=("method", "period"))
    pp.to_csv(out / "summary_by_period.csv", index=False)
    summarise(sc, by=("method", "indicator", "geography")).to_csv(out / "summary_by_state.csv", index=False)
    show = [c for c in ["method", "period", "n", "relative_wis", "relative_wis_pooled", "mdape", "mdpe", "coverage95"]
            if c in pp.columns]
    print(pp[show].to_string(index=False))
    print("results written to", out)


if __name__ == "__main__":
    main()
