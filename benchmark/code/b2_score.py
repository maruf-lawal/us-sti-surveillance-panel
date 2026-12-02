#!/usr/bin/env python3
"""
b2_score.py - Score forecasts against reported cases.

Plain-language summary: scores the baseline forecasts (default) or any
forecast file in the same format, and writes the results to
benchmark/results/. To score your own forecasts:

    python benchmark/code/b2_score.py --forecasts my_forecasts.csv --out my_results

The file is checked against the required format first (see
benchmark/docs/SUBMISSION_FORMAT.md). Your forecasts are scored on exactly the
same states, years and horizons as the baselines they share, and their
relative WIS is computed against the persistence baseline on those same cells.
"""
import argparse

import pandas as pd

from scoring import BENCH, KEY, load_truth, score, summarise, validate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--forecasts", default=str(BENCH / "forecasts/baseline_forecasts.csv"))
    ap.add_argument("--out", default=str(BENCH / "results"))
    a = ap.parse_args()

    sub = pd.read_csv(a.forecasts, dtype={"fips": str})
    sub["fips"] = sub.fips.str.zfill(2)
    probs = validate(sub)
    if probs:
        raise SystemExit("Forecast file has problems:\n  - " + "\n  - ".join(probs))

    base = pd.read_csv(BENCH / "forecasts/baseline_forecasts.csv", dtype={"fips": str})
    if not sub.method.eq("persistence").any():
        # score the submission on its own cells, alongside persistence on the same cells
        cells = sub[KEY[1:]].drop_duplicates()
        sub = pd.concat([sub, base[base.method == "persistence"].merge(cells, on=KEY[1:])], ignore_index=True)

    truth = load_truth()
    sc = score(sub, truth)
    out = pd.io.common.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cols = KEY + ["geography", "target_year", "period", "point", "q0.025", "q0.25", "q0.5", "q0.75", "q0.975", "cases",
            "abs_error", "ape", "pct_error", "in50", "in95", "wis"]
    sc[cols].round(3).to_csv(out / "scores_by_forecast.csv", index=False)
    summarise(sc, by=("method", "indicator", "period", "horizon")).to_csv(out / "summary_by_indicator_period_horizon.csv", index=False)
    summarise(sc, by=("method", "indicator", "period")).to_csv(out / "summary_by_indicator_period.csv", index=False)
    summarise(sc, by=("method", "period")).to_csv(out / "summary_by_period.csv", index=False)
    st = summarise(sc, by=("method", "indicator", "geography"))
    st.to_csv(out / "summary_by_state.csv", index=False)
    print(summarise(sc, by=("method", "period")).to_string(index=False))
    print("results written to", out)


if __name__ == "__main__":
    main()
