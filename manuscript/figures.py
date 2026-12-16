#!/usr/bin/env python3
"""figures.py - Figures in the manuscript (fig1-fig4) and supplement (figS1), from archived files."""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import numpy as np
import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(__file__).resolve().parent / "outputs/figures"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 9, "font.family": "serif", "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight",
                     "pdf.fonttype": 42, "svg.hashsalt": "x"})
META = {"CreationDate": None, "ModDate": None, "Producer": None, "Creator": None}

P = pd.read_csv(REPO / "data/processed/sti_state_panel.csv", dtype={"fips": str}, low_memory=False)
T = P[(P.sex == "both") & (P.age_group == "all_ages")]
NAT, ST = T[T.level == "national"], T[T.level == "state"]
IP = pd.read_csv(REPO / "benchmark/results/summary_by_indicator_period.csv")
SC = pd.read_csv(REPO / "benchmark/results/scores_by_forecast.csv", dtype={"fips": str})
FC = pd.read_csv(REPO / "benchmark/forecasts/baseline_forecasts.csv", dtype={"fips": str})
IND = {"chlamydia": "Chlamydia", "ps_syphilis": "P&S\nsyphilis", "early_syphilis": "Early\nsyphilis",
       "congenital_syphilis": "Congenital\nsyphilis"}
METH = ["mean5", "linear5", "loglinear5", "combination", "damped"]
COL = dict(zip(["persistence"] + METH, ["#000000", "#7f7f7f", "#1f4e79", "#c55a11", "#548235", "#7030a0"]))
MK = dict(zip(["persistence"] + METH, ["o", "s", "^", "v", "D", "P"]))
PER = ["2010-2019", "2020-2021", "2022-2023"]


def save(fig, name):
    fig.savefig(OUT / name, metadata=META)
    plt.close(fig)


# Figure 1: national rates
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.8))
s = NAT[NAT.indicator == "chlamydia"].sort_values("year")
a1.plot(s.year, s.cdc_rate, color="#1f4e79", lw=1.6, label="Chlamydia (left axis)")
a1.set_ylabel("Chlamydia per 100,000")
a1b = a1.twinx()
a1b.spines["right"].set_visible(True)
for ind, lab, col, ls in [("early_syphilis", "Early syphilis*", "#c55a11", "-"), ("ps_syphilis", "P&S syphilis", "#7f6000", "--")]:
    s = NAT[NAT.indicator == ind].sort_values("year")
    a1b.plot(s.year, s.cdc_rate, color=col, lw=1.6, ls=ls, label=lab + " (right axis)")
a1b.set_ylabel("Syphilis per 100,000")
h = a1.get_lines() + a1b.get_lines()
a1.legend(h, [l.get_label() for l in h], frameon=False, fontsize=7, loc="upper left")
s = NAT[NAT.indicator == "congenital_syphilis"].sort_values("year")
a2.plot(s.year, s.cdc_rate, color="#7030a0", lw=1.6)
a2.set_ylabel("Congenital syphilis per\n100,000 live births")
for ax, t in [(a1, "(a) Chlamydia and syphilis"), (a2, "(b) Congenital syphilis")]:
    ax.set_xlim(2000, 2024.5); ax.set_xlabel("Year"); ax.set_title(t, fontsize=9, loc="left")
    ax.axvspan(2023.5, 2024.5, color="0.9", lw=0)
fig.tight_layout()
save(fig, "fig1_national.pdf")

# Figure 2: state P&S syphilis rates, 2013 and 2023
ps = ST[ST.indicator == "ps_syphilis"].pivot_table(index="geography", columns="year", values="rate_census_per_100k")
d = ps[[2013, 2023]].sort_values(2023)
fig, ax = plt.subplots(figsize=(3.4, 6.0))
y = np.arange(len(d))
ax.hlines(y, d[2013], d[2023], color="0.75", lw=1)
ax.plot(d[2013], y, "o", color="0.55", ms=2.6, label="2013")
ax.plot(d[2023], y, "o", color="#7f6000", ms=2.6, label="2023")
ax.set_yticks(y, d.index, fontsize=4.9)
ax.set_xscale("log")
ax.set_xticks([0.5, 1, 2, 5, 10, 20, 50])
ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:g}"))
ax.xaxis.set_minor_formatter(mt.NullFormatter())
ax.grid(axis="x", color="0.92", lw=0.6)
ax.set_xlabel("P&S syphilis per 100,000 (log scale)", fontsize=7)
ax.tick_params(axis="x", labelsize=6.5)
ax.legend(frameon=False, loc="lower right", fontsize=6.5)
ax.set_ylim(-1, len(d))
fig.tight_layout()
save(fig, "fig2_state_ps.pdf")

# Figure 3: relative WIS by indicator, method and period (point plot, log scale)
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True)
for ax, per in zip(axes, PER):
    dd = IP[IP.period == per]
    for j, m in enumerate(METH):
        v = [dd[(dd.method == m) & (dd.indicator == i)].relative_wis.iloc[0] for i in IND]
        ax.scatter(np.arange(4) + (j - 2) * 0.13, v, color=COL[m], marker=MK[m], s=16, label=m, zorder=3, lw=0)
        for x, val in zip(np.arange(4) + (j - 2) * 0.13, v):
            if val > 3:
                ax.annotate(f"{val:.2f}", (x, val), xytext=(4, -2), textcoords="offset points", fontsize=6)
    ax.axhline(1, color="0.2", lw=0.8, ls="--", zorder=1)
    ax.set_yscale("log")
    ax.set_yticks([0.8, 1, 1.25, 1.5, 2, 3, 4], ["0.8", "1", "1.25", "1.5", "2", "3", "4"])
    ax.yaxis.set_minor_locator(mt.NullLocator())
    ax.set_xticks(range(4), list(IND.values()), fontsize=7)
    ax.set_title(f"Target years {per.replace('-', '–')}", fontsize=8.5)
    ax.grid(axis="y", color="0.93", lw=0.5)
axes[0].set_ylabel("Relative WIS (persistence = 1)")
axes[2].legend(frameon=False, fontsize=6.5, loc="upper right", handletextpad=0.2)
fig.tight_layout()
save(fig, "fig3_relative_wis.pdf")

# Figure 4: 95% interval coverage by horizon
cov = SC.groupby(["method", "period", "horizon"]).in95.mean().mul(100)
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.5), sharey=True)
for ax, per in zip(axes, PER):
    for m in ["persistence"] + METH:
        c = cov.loc[m, per]
        ax.plot(c.index, c.values, marker=MK[m], ms=3.5, lw=1.1, color=COL[m], label=m)
    ax.axhline(95, color="0.2", lw=0.8, ls="--")
    ax.set_xticks([1, 2, 3]); ax.set_xlabel("Years ahead")
    ax.set_title(f"Target years {per.replace('-', '–')}", fontsize=8.5)
axes[0].set_ylabel("Coverage of 95% interval (%)")
axes[0].legend(frameon=False, fontsize=6.3, loc="lower left", ncol=2, handletextpad=0.2, columnspacing=0.8)
fig.tight_layout()
save(fig, "fig4_coverage.pdf")

# Figure S1: one-year-ahead chlamydia forecasts, persistence and damped trend, for the states with
# the largest, median and smallest reported chlamydia count in 2023 (fixed rule)
ch = ST[ST.indicator == "chlamydia"]
c23 = ch[ch.year == 2023].sort_values("cases")
pick = [c23.iloc[-1], c23.iloc[len(c23) // 2], c23.iloc[0]]
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.5))
for ax, row in zip(axes, pick):
    tr = ch[ch.fips == row.fips].sort_values("year")
    tr = tr[tr.year.between(2005, 2023)]
    ax.plot(tr.year, tr.cases, color="0.1", lw=1.4, label="Reported")
    for m, ls in [("persistence", "--"), ("damped", ":")]:
        f = FC[(FC.method == m) & (FC.indicator == "chlamydia") & (FC.fips == row.fips) & (FC.horizon == 1)
               & (FC.target_year <= 2023)].sort_values("target_year")
        ax.fill_between(f.target_year, f["q0.025"], f["q0.975"], color=COL[m], alpha=0.10, lw=0)
        ax.plot(f.target_year, f["q0.025"], color=COL[m], lw=0.5, alpha=0.6)
        ax.plot(f.target_year, f["q0.975"], color=COL[m], lw=0.5, alpha=0.6)
        ax.plot(f.target_year, f.point, color=COL[m], lw=1.1, ls=ls, label=f"{m}, point and 95% interval")
    ax.axvline(2009.5, color="0.5", lw=0.7, ls="-.")
    ax.set_title(row.geography, fontsize=8.5)
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlim(2005.5, 2023.5)
axes[0].set_ylabel("Chlamydia cases")
axes[0].legend(frameon=False, fontsize=5.8, loc="upper left")
fig.tight_layout()
save(fig, "figS1_examples.pdf")
print("figures written:", ", ".join(p.name for p in sorted(OUT.iterdir())), "| S1 states:", [r.geography for r in pick])
