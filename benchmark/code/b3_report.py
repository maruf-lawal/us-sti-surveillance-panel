#!/usr/bin/env python3
"""
b3_report.py - Results tables and figures for the baseline forecasts.

Plain-language summary: reads benchmark/results/ and writes
benchmark/results/RESULTS.md (the main results in plain tables) and two
figures in benchmark/figures/. You do not need to open this script.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scoring import BENCH, INDICATORS, PANEL_DOI, PERIODS

R = BENCH / "results"
FIG = BENCH / "figures"
FIG.mkdir(exist_ok=True)
NAMES = {"chlamydia": "Chlamydia", "ps_syphilis": "P&S syphilis", "early_syphilis": "Early syphilis",
         "congenital_syphilis": "Congenital syphilis"}
METHODS = ["persistence", "mean5", "linear5", "loglinear5", "combination", "damped"]
COLORS = dict(zip(METHODS, ["#404040", "#7f7f7f", "#1f4e79", "#c55a11", "#548235", "#7030a0"]))
SRC = f"Data: U.S. State Syphilis and Chlamydia Surveillance Panel v1.0.0 (doi:{PANEL_DOI}), 50 states and DC."
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})

ip = pd.read_csv(R / "summary_by_indicator_period.csv")
iph = pd.read_csv(R / "summary_by_indicator_period_horizon.csv")
pp = pd.read_csv(R / "summary_by_period.csv")

# Figure 1: relative WIS by method, infection and period (all horizons)
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
w = 0.135
for ax, per in zip(axes, PERIODS):
    d = ip[ip.period == per]
    for j, m in enumerate(METHODS):
        v = [d[(d.method == m) & (d.indicator == i)].relative_wis.iloc[0] for i in INDICATORS]
        ax.bar(np.arange(4) + (j - 2.5) * w, v, w, color=COLORS[m], label=m)
    ax.axhline(1, color="0.3", lw=0.8, ls="--")
    ax.set_xticks(range(4), [NAMES[i] for i in INDICATORS], rotation=20, ha="right", fontsize=8)
    ax.set_title(f"Target years {per}")
axes[0].set_ylabel("Relative WIS (persistence = 1; lower is better)")
axes[0].legend(frameon=False, fontsize=8)
fig.text(0.01, 0.01, SRC, fontsize=7, color="0.4")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(FIG / "fig1_relative_wis.png")
plt.close(fig)

# Figure 2: 95% interval coverage by horizon (all infections, by period)
fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
cov = pd.read_csv(R / "scores_by_forecast.csv").groupby(["method", "period", "horizon"]).in95.mean().mul(100)
for ax, per in zip(axes, PERIODS):
    for m in METHODS:
        c = cov.loc[m, per]
        ax.plot(c.index, c.values, marker="o", color=COLORS[m], label=m)
    ax.axhline(95, color="0.3", lw=0.8, ls="--")
    ax.set_xticks([1, 2, 3])
    ax.set_xlabel("Years ahead")
    ax.set_title(f"Target years {per}")
axes[0].set_ylabel("Share of outcomes inside the 95% range (%)")
axes[0].legend(frameon=False, fontsize=8)
fig.text(0.01, 0.01, SRC, fontsize=7, color="0.4")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "fig2_coverage95.png")
plt.close(fig)


# RESULTS.md
def table(df, cols, heads):
    lines = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) if not isinstance(r[c], float) else f"{r[c]:.2f}" for c in cols) + " |")
    return "\n".join(lines)


md = ["# Results: baseline forecasts", "",
      "Produced by `benchmark/code/b3_report.py` from the files in this folder. All forecasts are for reported annual cases in the 50 states and DC; scores pool the 1-, 2- and 3-year horizons unless stated.", "",
      "Columns: **rel. WIS** = relative weighted interval score against persistence (geometric mean over states; below 1 is better than persistence); **MdAPE** = median absolute percentage error of the point forecast; **bias** = median percentage error (negative = forecasts below what was reported); **cov. 50 / 95** = share of reported values inside the 50% and 95% ranges (ideal: 50 and 95).", ""]
md += ["## All infections, by period", "",
       table(pp, ["method", "period", "n", "relative_wis", "mdape", "median_pct_error", "coverage50", "coverage95"],
             ["Method", "Target years", "Forecasts", "Rel. WIS", "MdAPE %", "Bias %", "Cov. 50 %", "Cov. 95 %"]), ""]
for i in INDICATORS:
    d = ip[ip.indicator == i]
    md += [f"## {NAMES[i]}", "",
           table(d, ["method", "period", "n", "relative_wis", "mdape", "median_pct_error", "coverage50", "coverage95"],
                 ["Method", "Target years", "Forecasts", "Rel. WIS", "MdAPE %", "Bias %", "Cov. 50 %", "Cov. 95 %"]), ""]
md += ["Results by horizon are in `summary_by_indicator_period_horizon.csv`, by state in `summary_by_state.csv`, and for every single forecast in `scores_by_forecast.csv`.", ""]
(R / "RESULTS.md").write_text("\n".join(md))
print("wrote", R / "RESULTS.md", "and figures in", FIG)
