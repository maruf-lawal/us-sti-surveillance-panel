#!/usr/bin/env python3
"""
analyses.py - Every result reported in the manuscript and its supplement.

Reads the archived panel (data/processed/) and benchmark (benchmark/forecasts,
benchmark/results) files, runs the sensitivity analyses with variants.py, and
writes tables to outputs/tables/ and scalar results to outputs/results.json.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

import variants as V

REPO = V.REPO
sys.path.insert(0, str(REPO / "benchmark/code"))
from scoring import INDICATORS, MATCH, PERIODS, QCOLS, QUANTILES, score, summarise  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "outputs"
TAB = OUT / "tables"
TAB.mkdir(parents=True, exist_ok=True)
R = {}
METHODS = ["persistence", "mean5", "linear5", "loglinear5", "combination", "damped"]
PER = list(PERIODS)

FC = pd.read_csv(REPO / "benchmark/forecasts/baseline_forecasts.csv", dtype={"fips": str})
SC = pd.read_csv(REPO / "benchmark/results/scores_by_forecast.csv", dtype={"fips": str})
PP = pd.read_csv(REPO / "benchmark/results/summary_by_period.csv")
IP = pd.read_csv(REPO / "benchmark/results/summary_by_indicator_period.csv")
IPH = pd.read_csv(REPO / "benchmark/results/summary_by_indicator_period_horizon.csv")
truth, _ = V.check_default(FC)


def rel_equal(sc, by=("method", "period")):
    return summarise(sc, by=by).set_index(list(by)).relative_wis


def scored(fc, tr=truth, years=range(2010, 2024)):
    return score(fc, tr, years)[0]


# ---- 1. Main results (archived)
R["n_forecasts"] = len(FC)
R["n_scored"] = len(SC)
R["n_scored_per_method"] = len(SC) // SC.method.nunique()
R["n_origin_min"], R["n_origin_max"] = int(FC.origin_year.min()), int(FC.origin_year.max())
R["n_before_2010"] = int((FC.target_year < 2010).sum())
R["n_after_2023"] = int((FC.target_year > 2023).sum())
R["n_after_2023_by_year"] = FC[FC.target_year > 2023].groupby("target_year").size().to_dict()
nsc = pd.read_csv(REPO / "benchmark/results/not_scored.csv", dtype={"fips": str})
R["n_not_scored_no_value"] = int((nsc.reason.str.startswith("no reported")).sum())
R["n_per_method_by_period"] = SC[SC.method == "persistence"].groupby("period").size().to_dict()
p0 = SC[SC.method == "persistence"]
z = p0[p0.cases == 0]
R["zero_records_per_method"] = len(z)
R["zero_distinct"] = z.groupby(["fips", "indicator", "target_year"]).ngroups
R["zero_cs_records"] = int((z.indicator == "congenital_syphilis").sum())
R["zero_cs_share_pct"] = round(R["zero_cs_records"] / len(z) * 100, 1)
R["zero_cs_of_cs_pct"] = round(R["zero_cs_records"] / (p0.indicator == "congenital_syphilis").sum() * 100, 1)
R["zero_states"] = z.fips.nunique()
PP.to_csv(TAB / "main_by_period.csv", index=False)
IP.to_csv(TAB / "main_by_indicator_period.csv", index=False)

# ---- 2. Point forecast vs median of the forecast quantiles
SC["ape_median"] = np.where(SC.cases > 0, (SC["q0.5"] - SC.cases).abs() / SC.cases * 100, np.nan)
pm = SC.groupby(["method", "period"]).agg(mdape_point=("ape", "median"), mdape_median=("ape_median", "median")).reset_index()
pm.to_csv(TAB / "S5_point_vs_median_by_period.csv", index=False)
SC.groupby(["method", "indicator", "period"]).agg(mdape_point=("ape", "median"), mdape_median=("ape_median", "median")) \
  .reset_index().to_csv(TAB / "S5_point_vs_median_by_indicator.csv", index=False)
eq = FC[FC.target_year <= 2023]
R["share_median_differs_pct"] = round(float((~np.isclose(SC.point, SC["q0.5"])).mean() * 100), 1)
R["pers_median_above_point_pct"] = round(float((p0["q0.5"] > p0.point).mean() * 100), 1)
for per in PER:
    for m in METHODS:
        r = pm[(pm.method == m) & (pm.period == per)].iloc[0]
        R[f"mdape_point|{m}|{per}"] = round(r.mdape_point, 1)
        R[f"mdape_median|{m}|{per}"] = round(r.mdape_median, 1)

# ---- 3. Underprediction by persistence
for per in PER:
    d = p0[p0.period == per]
    R[f"pers_under_all|{per}"] = round(float((d.point < d.cases).mean() * 100), 1)
    R[f"pers_under_pos|{per}"] = round(float((d[d.cases > 0].point < d[d.cases > 0].cases).mean() * 100), 1)
ui = p0.assign(under=p0.point < p0.cases).groupby(["indicator", "period"]).under.mean().mul(100).round(1)
ui.reset_index().to_csv(TAB / "S9_persistence_underprediction_by_indicator.csv", index=False)
for (i, per), v in ui.items():
    R[f"pers_under|{i}|{per}"] = v

# ---- 4. Coverage, direction of misses
SC["below"] = SC.cases < SC["q0.025"]
SC["above"] = SC.cases > SC["q0.975"]
cd = SC.groupby(["method", "indicator", "period"]).agg(n=("wis", "size"), inside=("in95", "sum"),
                                                       below=("below", "sum"), above=("above", "sum")).reset_index()
cd["coverage95"] = (cd.inside / cd.n * 100).round(1)
cd.to_csv(TAB / "S9_coverage_direction.csv", index=False)
cdp = SC.groupby(["method", "period"]).agg(n=("wis", "size"), inside=("in95", "sum"), below=("below", "sum"),
                                           above=("above", "sum")).reset_index()
for _, r in cdp[cdp.method == "persistence"].iterrows():
    R[f"pers_misses|{r.period}"] = int(r.n - r.inside)
    R[f"pers_below|{r.period}"] = int(r.below)
    R[f"pers_above|{r.period}"] = int(r.above)
for _, r in cd[cd.method == "persistence"].iterrows():
    R[f"pers_cov95|{r.indicator}|{r.period}"] = r.coverage95
    R[f"pers_miss|{r.indicator}|{r.period}"] = int(r.n - r.inside)
    R[f"pers_below|{r.indicator}|{r.period}"] = int(r.below)
cov50 = SC.groupby(["method", "indicator", "period"]).in50.mean().mul(100).round(1)
R["pers_cov50|chlamydia|2020-2021"] = cov50.loc[("persistence", "chlamydia", "2020-2021")]
covh = SC.groupby(["method", "period", "horizon"]).in95.mean().mul(100).round(1)
covh.reset_index().to_csv(TAB / "coverage_by_horizon.csv", index=False)
for m in METHODS:
    for per in PER:
        for h in [1, 2, 3]:
            R[f"cov95|{m}|{per}|h{h}"] = covh.loc[(m, per, h)]

# ---- 5. Recentred ranges: is persistence's upward shift behind the downward misses?
cen = scored(V.add_quantiles(V.point_table(truth), truth, center=True))
cen["below"] = cen.cases < cen["q0.025"]
cc = cen[cen.method == "persistence"].groupby(["indicator", "period"]).agg(
    coverage95=("in95", "mean"), below=("below", "sum")).reset_index()
cc["coverage95"] = (cc.coverage95 * 100).round(1)
cc.to_csv(TAB / "S10_recentred_persistence.csv", index=False)
for _, r in cc.iterrows():
    R[f"recentred_cov95|{r.indicator}|{r.period}"] = r.coverage95
    R[f"recentred_below|{r.indicator}|{r.period}"] = int(r.below)
cen_p = cen[cen.method == "persistence"][MATCH + ["wis"]].rename(columns={"wis": "wis_c"})
arc_p = SC[SC.method == "persistence"][MATCH + ["wis", "period"]]
mm = arc_p.merge(cen_p, on=MATCH)
for per in PER:
    d = mm[mm.period == per].groupby(["indicator", "fips"])[["wis", "wis_c"]].mean()
    R[f"recentred_vs_archived_persistence|{per}"] = round(float(np.exp(np.log(d.wis_c / d.wis).mean())), 3)

# ---- 6. Pooled vs equal weighting; implicit weights
s2 = PP[["method", "period", "relative_wis", "relative_wis_pooled"]]
s2.to_csv(TAB / "S2_pooled_vs_equal.csv", index=False)
pw = SC[SC.method == "persistence"].groupby(["period", "fips", "indicator"]).wis.mean().unstack()
share = pw.div(pw.sum(axis=1), axis=0).groupby("period").mean().mul(100).round(1)
share.to_csv(TAB / "S2_implicit_weights.csv")
for per in PER:
    R[f"chl_weight|{per}"] = share.loc[per, "chlamydia"]
    R[f"cs_weight|{per}"] = share.loc[per, "congenital_syphilis"]
for _, r in s2.iterrows():
    R[f"rel|{r.method}|{r.period}"] = r.relative_wis
    R[f"relpooled|{r.method}|{r.period}"] = r.relative_wis_pooled
for _, r in IP.iterrows():
    R[f"rel|{r.method}|{r.indicator}|{r.period}"] = r.relative_wis

# ---- 7. Maryland sensitivity
tr_ret = V.truth_as_returned()
fc_ret = V.add_quantiles(V.point_table(tr_ret), tr_ret)
s_ret = scored(fc_ret, tr_ret)
tr_nomd = truth[truth.fips != "24"]
s_nomd = scored(V.add_quantiles(V.point_table(tr_nomd), tr_nomd), tr_nomd)
s1 = pd.DataFrame({"primary": rel_equal(SC), "maryland_2021_as_returned": rel_equal(s_ret),
                   "maryland_excluded": rel_equal(s_nomd)}).reset_index()
s1.to_csv(TAB / "S1_maryland.csv", index=False)
d = s1[s1.method != "persistence"]
R["md_max_change_as_returned"] = round(float((d.maryland_2021_as_returned - d.primary).abs().max()), 3)
R["md_max_change_excluded"] = round(float((d.maryland_excluded - d.primary).abs().max()), 3)
R["md_best_is_persistence_all"] = bool(all((s1.groupby("period")[c].idxmin().map(s1.method) == "persistence").all()
                                       for c in ["primary", "maryland_2021_as_returned", "maryland_excluded"]))

# ---- 8. Point-forecast window 3, 5, 7 (common cells, target years 2012-2023)
runs = {}
for w in [3, 5, 7]:
    # common first origin (2006) for every window, so only the point-forecast window changes
    runs[w] = scored(V.add_quantiles(V.point_table(truth, window=w, first_origin=2006), truth), years=range(2012, 2024))
common = None
for w, s in runs.items():
    c = s[s.method == "persistence"][MATCH]
    common = c if common is None else common.merge(c, on=MATCH)
rows = []
for w, s in runs.items():
    s = s.merge(common, on=MATCH)
    s["period"] = s.target_year.map(lambda y: "2012-2019" if y < 2020 else ("2020-2021" if y < 2022 else "2022-2023"))
    r = rel_equal(s).rename(f"window_{w}")
    rows.append(r)
s3 = pd.concat(rows, axis=1).reset_index()
s3.to_csv(TAB / "S3_point_window.csv", index=False)
R["s3_best_all_persistence"] = bool(all((s3.groupby("period")[c].idxmin().map(s3.method) == "persistence").all()
                                     for c in ["window_3", "window_5", "window_7"]))
R["s3_n_common_per_method"] = len(common)

# ---- 9. Error window 5, 10, 15
pts = V.point_table(truth)
rows = []
for ew in [5, 10, 15]:
    s = scored(V.add_quantiles(pts, truth, error_years=ew))
    rows.append(rel_equal(s).rename(f"errors_{ew}y"))
    if ew == 10:
        assert np.allclose(rows[-1].sort_index(), rel_equal(SC).sort_index())
s4 = pd.concat(rows, axis=1).reset_index()
s4.to_csv(TAB / "S4_error_window.csv", index=False)
wins = {}
for c in ["errors_5y", "errors_10y", "errors_15y"]:
    for per, g in s4.groupby("period"):
        wins[(c, per)] = g.set_index("method")[c].idxmin()
R["s4_winners"] = {f"{c}|{p}": v for (c, p), v in wins.items()}
R["s4_mean5_5y_2020"] = round(float(s4[(s4.method == "mean5") & (s4.period == "2020-2021")].errors_5y.iloc[0]), 3)

# ---- 10. linear5 without its zero-forecast errors (diagnostic) and without early syphilis
s6 = scored(V.add_quantiles(pts, truth, drop_zero_errors_for=("linear5",)))
d0 = SC[(SC.method == "linear5") & (SC.indicator == "early_syphilis") & (SC.period == "2010-2019")]
d1 = s6[(s6.method == "linear5") & (s6.indicator == "early_syphilis") & (s6.period == "2010-2019")]
R["lin_es_wis_orig"] = round(float(d0.wis.mean()), 1)
R["lin_es_wis_diag"] = round(float(d1.wis.mean()), 1)
R["lin_es_cov_orig"] = round(float(d0.in95.mean() * 100), 1)
R["lin_es_cov_diag"] = round(float(d1.in95.mean() * 100), 1)
r_diag = rel_equal(s6)
noes = SC[SC.indicator != "early_syphilis"]
r_noes = rel_equal(noes)
s6t = pd.DataFrame({"primary": rel_equal(SC), "linear5_zero_errors_dropped": r_diag,
                    "without_early_syphilis": r_noes}).reset_index()
s6t.to_csv(TAB / "S6_linear5_diag_and_without_early.csv", index=False)
for per in PER:
    R[f"lin_rel_diag|{per}"] = round(float(r_diag.loc[("linear5", per)]), 3)
R["noes_best_all_persistence"] = bool((s6t.groupby("period").without_early_syphilis.idxmin().map(s6t.method) == "persistence").all())

# ---- 11. Upper-limit ratio (upper 97.5% limit / positive point forecast)
pos = SC[(SC.point > 0) & (SC.indicator == "early_syphilis")]
ratio = (pos["q0.975"] / pos.point).groupby([pos.method, pos.period]).median().round(1)
ratio.reset_index(name="median_upper_ratio").to_csv(TAB / "upper_limit_ratio_early_syphilis.csv", index=False)
for m in METHODS:
    R[f"upper_ratio_es|{m}|2010-2019"] = ratio.loc[(m, "2010-2019")]

# ---- 12. WIS decomposition (dispersion, overprediction, underprediction)
qs = np.array(QUANTILES)
q = SC[QCOLS].to_numpy(float)
y = SC.cases.to_numpy(float)[:, None]
disp = np.zeros(len(SC)); over = np.zeros(len(SC)); under = np.zeros(len(SC))
K = 11
for k in range(K):
    lo, hi = q[:, k], q[:, -1 - k]
    alpha = 2 * qs[k]
    disp += alpha / 2 * (hi - lo)
    over += np.where(y[:, 0] < lo, lo - y[:, 0], 0)
    under += np.where(y[:, 0] > hi, y[:, 0] - hi, 0)
med = q[:, 11]
over += 0.5 * np.where(y[:, 0] < med, med - y[:, 0], 0)
under += 0.5 * np.where(y[:, 0] > med, y[:, 0] - med, 0)
SC["dispersion"], SC["overprediction"], SC["underprediction"] = disp / (K + 0.5), over / (K + 0.5), under / (K + 0.5)
recon = SC.dispersion + SC.overprediction + SC.underprediction
R["wis_decomp_max_abs_diff"] = round(float((recon - SC.wis).abs().max()), 4)
dec = SC.groupby(["method", "indicator", "period"])[["wis", "dispersion", "overprediction", "underprediction"]].mean().round(1)
dec.reset_index().to_csv(TAB / "S8_wis_decomposition.csv", index=False)
a = dec.loc[("linear5", "early_syphilis", "2010-2019")]
b = dec.loc[("persistence", "early_syphilis", "2010-2019")]
R["dec_lin_es_wis"], R["dec_pers_es_wis"] = a.wis, b.wis
R["dec_share_dispersion_gap_pct"] = round(float((a.dispersion - b.dispersion) / (a.wis - b.wis) * 100), 0)
c = dec.loc[("combination", "early_syphilis", "2010-2019")]
R["dec_comb_share_dispersion_gap_pct"] = round(float((c.dispersion - b.dispersion) / (c.wis - b.wis) * 100), 0)

# ---- 13. Forecasts truncated at zero (negative before truncation), scored cells
pt = V.point_table(truth)
pt = pt.merge(SC[SC.method == "persistence"][MATCH], on=MATCH)
TOL = 1e-9   # values within TOL of zero are zero, not negative (floating-point noise)
neg = {m: int((pt[pt.method == m].raw < -TOL).sum()) for m in ["linear5", "loglinear5"]}
dr = V.damped_raw(truth, pt[pt.method == "damped"][MATCH])
neg["damped"] = int((dr.raw_damped < -TOL).sum())
R["truncated"] = neg
negi = pt[pt.method.isin(["linear5", "loglinear5"])].assign(neg=lambda d: d.raw < -TOL).groupby(["method", "indicator"]).neg.sum()
negd = dr.assign(neg=dr.raw_damped < -TOL).groupby("indicator").neg.sum()
tt = pd.concat([negi.unstack(0), negd.rename("damped")], axis=1).fillna(0).astype(int)
tt.to_csv(TAB / "S9_truncated_at_zero.csv")

# ---- 14. States where the best alternative beats persistence; jurisdiction counts
ref = SC[SC.method == "persistence"][MATCH + ["wis"]].rename(columns={"wis": "ref"})
mm = SC.merge(ref, on=MATCH)
st = mm.groupby(["method", "indicator", "period", "fips"])[["wis", "ref"]].mean().reset_index()
st["better"] = st.wis < st.ref
cnt = st.groupby(["method", "indicator", "period"]).agg(states_better=("better", "sum"), states=("better", "size")).reset_index()
cnt.to_csv(TAB / "S9_states_better_than_persistence.csv", index=False)
R["lin_es_2010_states_better"] = int(cnt[(cnt.method == "linear5") & (cnt.indicator == "early_syphilis") & (cnt.period == "2010-2019")].states_better.iloc[0])
R["damped_ch_2020_states_better"] = int(cnt[(cnt.method == "damped") & (cnt.indicator == "chlamydia") & (cnt.period == "2020-2021")].states_better.iloc[0])
ipm = IP[IP.method != "persistence"]
R["n_ind_period_below1"] = int((ipm.relative_wis < 1).sum())
R["n_ind_period_total"] = len(ipm)
R["n_ind_period_below1_2020"] = int(((ipm.relative_wis < 1) & (ipm.period == "2020-2021")).sum())
R["n_ind_period_below095"] = int((ipm.relative_wis < 0.95).sum())
R["best_ind_rel"] = ipm.sort_values("relative_wis").iloc[0][["method", "indicator", "period", "relative_wis"]].to_dict()
low = IP.loc[IP.groupby(["indicator", "period"]).relative_wis.idxmin()][["indicator", "period", "method", "relative_wis"]]
low.to_csv(TAB / "lowest_wis_by_indicator_period.csv", index=False)
R["pers_lowest_cells"] = int((low.method == "persistence").sum())

# ---- 15. MAE by indicator (all forecasts, including zero counts)
SC.groupby(["method", "indicator", "period"]).abs_error.mean().round(1).reset_index(name="mae") \
  .to_csv(TAB / "S9_mae_by_indicator.csv", index=False)

# ---- 16. 2020 and 2021 separately; horizons
s20 = SC[SC.period == "2020-2021"].copy()
s20["period"] = s20.target_year.astype(str)
r20 = rel_equal(s20).reset_index()
r20.to_csv(TAB / "S9_2020_2021_by_year.csv", index=False)
hz = SC.copy()
hz["period"] = hz.period + " h" + hz.horizon.astype(str)
rel_equal(hz).reset_index().to_csv(TAB / "S9_by_horizon.csv", index=False)

# ---- 17. Pooled error sample sizes
obs = truth.rename(columns={"year": "target_year"})
pts_e = pts.merge(obs[["fips", "indicator", "target_year", "cases"]], on=["fips", "indicator", "target_year"])
sizes = []
for (m, ind, h), g in pts_e.groupby(["method", "indicator", "horizon"]):
    for T in sorted(pts[(pts.method == m) & (pts.indicator == ind) & (pts.horizon == h)].origin_year.unique()):
        n = int(((g.target_year <= T) & (g.target_year > T - 10)).sum())
        if n >= 30:
            sizes.append(n)
R["errors_min"], R["errors_max"] = int(min(sizes)), int(max(sizes))

(OUT / "results.json").write_text(json.dumps(R, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
print(len(R), "results written")
