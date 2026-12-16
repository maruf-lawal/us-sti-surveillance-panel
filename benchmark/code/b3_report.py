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
import matplotlib.ticker
import numpy as np
import pandas as pd

from scoring import BENCH, INDICATORS, PANEL_DOI, PANEL_VERSION, PERIODS

R = BENCH / "results"
FIG = BENCH / "figures"
FIG.mkdir(exist_ok=True)
NAMES = {"chlamydia": "Chlamydia", "ps_syphilis": "P&S syphilis", "early_syphilis": "Early syphilis",
         "congenital_syphilis": "Congenital syphilis"}
METHODS = ["persistence", "mean5", "linear5", "loglinear5", "combination", "damped"]
COLORS = dict(zip(METHODS, ["#404040", "#7f7f7f", "#1f4e79", "#c55a11", "#548235", "#7030a0"]))
SRC = f"Data: U.S. State Syphilis and Chlamydia Surveillance Panel v{PANEL_VERSION} (doi:{PANEL_DOI}), 50 states and DC."
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})

ip = pd.read_csv(R / "summary_by_indicator_period.csv")
iph = pd.read_csv(R / "summary_by_indicator_period_horizon.csv")
pp = pd.read_csv(R / "summary_by_period.csv")

# Figure 1: relative WIS by method, indicator and period (all horizons), log scale
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
MK = dict(zip(METHODS, ["o", "s", "^", "v", "D", "P"]))
for ax, per in zip(axes, PERIODS):
    d = ip[ip.period == per]
    for j, m in enumerate(METHODS[1:]):
        v = [d[(d.method == m) & (d.indicator == i)].relative_wis.iloc[0] for i in INDICATORS]
        ax.scatter(np.arange(4) + (j - 2) * 0.12, v, color=COLORS[m], marker=MK[m], s=28, label=m, zorder=3)
    ax.axhline(1, color="0.3", lw=0.8, ls="--")
    ax.set_yscale("log")
    ax.set_yticks([0.8, 1, 1.25, 1.5, 2, 3, 4], ["0.8", "1", "1.25", "1.5", "2", "3", "4"])
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xticks(range(4), [NAMES[i].replace(" ", "\n", 1) for i in INDICATORS], fontsize=8)
    ax.set_title(f"Target years {per}")
axes[0].set_ylabel("Relative WIS (persistence = 1, dashed; log scale)")
axes[0].legend(frameon=False, fontsize=8)
fig.text(0.01, 0.01, SRC, fontsize=7, color="0.4")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(FIG / "fig1_relative_wis.png")
plt.close(fig)

# Figure 2: 95% interval coverage by horizon (four indicators pooled, by period)
fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
cov = pd.read_csv(R / "scores_by_forecast.csv").groupby(["method", "period", "horizon"]).in95.mean().mul(100)
for ax, per in zip(axes, PERIODS):
    for m in METHODS:
        c = cov.loc[m, per]
        ax.plot(c.index, c.values, marker=MK[m], color=COLORS[m], label=m)
    ax.axhline(95, color="0.3", lw=0.8, ls="--")
    ax.set_xticks([1, 2, 3])
    ax.set_xlabel("Years ahead")
    ax.set_title(f"Target years {per}")
axes[0].set_ylabel("Reported values inside the 95% prediction interval (%)")
axes[0].legend(frameon=False, fontsize=8)
fig.text(0.01, 0.01, SRC, fontsize=7, color="0.4")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "fig2_coverage95.png")
plt.close(fig)


# RESULTS.md
def table(df, cols, heads):
    lines = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) if not isinstance(r[c], float) else
                                     (f"{r[c]:.3f}" if c.startswith("relative") else f"{r[c]:.1f}") for c in cols) + " |")
    return "\n".join(lines)


md = ["# Results: baseline forecasts (benchmark version 1.1.0)", "",
      "Produced by `benchmark/code/b3_report.py` from the files in this folder. All forecasts are for reported annual cases in the 50 states and DC; scores pool the 1-, 2- and 3-year horizons unless stated. Maryland's 2021 counts, which CDC flags as suppressed, are not used (see `docs/TASK.md`).", "",
      "Columns: **rel. WIS** = relative weighted interval score against persistence: for each indicator and state, the method's mean WIS divided by persistence's on the same forecasts, then the geometric mean over states (and, when indicators are pooled, over indicators, so each counts equally). Below 1 is better than persistence. **Pooled rel. WIS** = the version 1.0.0 summary, which first averages WIS over indicators within each state and is therefore dominated by chlamydia. **MdAPE** = median absolute percentage error of the point forecast; **MdPE** = median percentage error (negative = forecasts below what was reported); **cov. 50 / 95** = share of reported values inside the 50% and 95% prediction intervals (nominal: 50 and 95). Percentage errors leave out targets with 0 reported cases.", ""]
md += ["## Four indicators, by period", "",
       table(pp, ["method", "period", "n", "relative_wis", "relative_wis_pooled", "mdape", "mdpe", "coverage50", "coverage95"],
             ["Method", "Target years", "Forecasts", "Rel. WIS", "Pooled rel. WIS", "MdAPE %", "MdPE %", "Cov. 50 %", "Cov. 95 %"]), ""]
for i in INDICATORS:
    d = ip[ip.indicator == i]
    md += [f"## {NAMES[i]}", "",
           table(d, ["method", "period", "n", "relative_wis", "mdape", "mdpe", "coverage50", "coverage95"],
                 ["Method", "Target years", "Forecasts", "Rel. WIS", "MdAPE %", "MdPE %", "Cov. 50 %", "Cov. 95 %"]), ""]
md += ["Results by horizon are in `summary_by_indicator_period_horizon.csv`, by state in `summary_by_state.csv`, and for every single forecast in `scores_by_forecast.csv`.", ""]
(R / "RESULTS.md").write_text("\n".join(md))
print("wrote", R / "RESULTS.md", "and figures in", FIG)
