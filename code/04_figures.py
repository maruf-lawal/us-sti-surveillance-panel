#!/usr/bin/env python3
"""
04_figures.py - Draw the three summary figures of the panel.

Plain-language summary: reads data/processed/sti_state_panel.csv and saves
three pictures in figures/:
  fig1_national_trends.png      national rates per 100,000, 2000-2024
  fig2_state_ps_syphilis_rates.png  primary and secondary syphilis rate by state and year
  fig3_state_chlamydia_rates.png    chlamydia rate by state and year
Rates use the panel's Census-based population (rate_census_per_100k), except
congenital syphilis, which uses CDC's rate per 100,000 live births.
You do not need to open this script.
"""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LogNorm

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = pd.read_csv(ROOT / "data/processed/sti_state_panel.csv", dtype={"fips": str})
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
SRC = "Source: CDC NCHHSTP AtlasPlus; U.S. Census Bureau population estimates. 2024 data are provisional."

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 100, "savefig.dpi": 200})
tot = P[(P.sex == "both") & (P.age_group == "all_ages")]

# Figure 1: national trends
nat = tot[tot.level == "national"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
series = [("chlamydia", "Chlamydia", "#1f4e79"), ("early_syphilis", "Early syphilis", "#c55a11"),
          ("ps_syphilis", "Primary and secondary syphilis", "#7f6000")]
a1b = a1.twinx()
for ind, lab, col in series:
    s = nat[nat.indicator == ind].sort_values("year")
    ax = a1 if ind == "chlamydia" else a1b
    ax.plot(s.year, s.rate_census_per_100k, color=col, lw=2, label=lab)
a1.set_ylabel("Chlamydia rate per 100,000")
a1b.set_ylabel("Syphilis rate per 100,000")
a1b.spines["right"].set_visible(True)
h = [l for ax in (a1, a1b) for l in ax.get_lines()]
a1.legend(h, [l.get_label() for l in h], frameon=False, loc="upper left", fontsize=9)
a1.set_title("United States, by infection")
cs = nat[nat.indicator == "congenital_syphilis"].sort_values("year")
a2.plot(cs.year, cs.cdc_rate, color="#7030a0", lw=2)
a2.set_ylabel("Congenital syphilis per 100,000 live births")
a2.set_title("United States, congenital syphilis")
for ax in (a1, a2):
    ax.set_xlabel("Year")
    ax.set_xlim(2000, 2024)
fig.text(0.01, 0.01, SRC, fontsize=7, color="0.4")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(FIG / "fig1_national_trends.png")
plt.close(fig)


# Figures 2 and 3: state-by-year rate heat maps (50 states and DC)
def heatmap(ind, title, fname):
    s = tot[(tot.level == "state") & (tot.indicator == ind)]
    m = s.pivot_table(index="geography", columns="year", values="rate_census_per_100k")
    m = m.loc[m[m.columns.max()].sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(10, 11))
    vals = m.values.astype(float)
    pos = vals[np.isfinite(vals) & (vals > 0)]
    im = ax.imshow(np.where(vals > 0, vals, np.nan), aspect="auto", cmap="viridis",
                   norm=LogNorm(vmin=pos.min(), vmax=pos.max()))
    ax.set_yticks(range(len(m)), m.index, fontsize=7)
    ax.set_xticks(range(0, len(m.columns), 2), m.columns[::2], fontsize=8)
    ax.set_title(f"{title} rate per 100,000 by state and year\n(states ordered by {m.columns.max()} rate)")
    cb = fig.colorbar(im, ax=ax, shrink=0.6, pad=0.02)
    cb.set_label("Rate per 100,000 (log scale)")
    fig.text(0.01, 0.005, "Source: CDC NCHHSTP AtlasPlus; U.S. Census Bureau population estimates. State data available through 2023. Grey cells: no data or zero cases.", fontsize=7, color="0.4")
    ax.set_facecolor("0.85")
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(FIG / fname)
    plt.close(fig)


heatmap("ps_syphilis", "Primary and secondary syphilis", "fig2_state_ps_syphilis_rates.png")
heatmap("chlamydia", "Chlamydia", "fig3_state_chlamydia_rates.png")
print("figures written to", FIG)
