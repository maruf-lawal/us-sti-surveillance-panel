#!/usr/bin/env python3
"""numbers.py - LaTeX number macros and tables for the manuscript and supplement.

Every number in the text comes from here (outputs/numbers.tex); tables are written
to outputs/tables_tex/. Inputs: archived panel and benchmark files and outputs/results.json.
"""
import json
import pathlib

import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(__file__).resolve().parent / "outputs"
TT = OUT / "tables_tex"
TT.mkdir(exist_ok=True)
R = json.load(open(OUT / "results.json"))
QA = json.load(open(REPO / "data/processed/qa_stats.json"))
P = pd.read_csv(REPO / "data/processed/sti_state_panel.csv", dtype={"fips": str}, low_memory=False)
T = P[(P.sex == "both") & (P.age_group == "all_ages")]
NAT, ST = T[T.level == "national"], T[T.level == "state"]
PP = pd.read_csv(REPO / "benchmark/results/summary_by_period.csv")
IP = pd.read_csv(REPO / "benchmark/results/summary_by_indicator_period.csv")
TAB = OUT / "tables"
M = {}
PK = {"2010-2019": "A", "2020-2021": "B", "2022-2023": "C"}
MK = {"persistence": "Pers", "mean5": "Mean", "linear5": "Lin", "loglinear5": "Log", "combination": "Comb", "damped": "Damp"}
IK = {"chlamydia": "Ch", "ps_syphilis": "Ps", "early_syphilis": "Es", "congenital_syphilis": "Cs"}


def m(name, v):
    assert name.isalpha(), name
    M[name] = v


def f0(x): return f"{x:,.0f}"
def f1(x): return f"{x:.1f}"
def f3(x): return f"{x:.3f}"


def nat(ind, yr, col="cases"):
    return NAT[(NAT.indicator == ind) & (NAT.year == yr)][col].iloc[0]


# ---- panel
m("panelRows", f0(QA["n_rows_total"]))
m("panelGeos", str(P.geography.nunique()))
m("rawFiles", str(len(list((REPO / "data/raw/atlasplus").glob("*.json")))))
m("spotN", str(QA["spot_checks_n"])); m("spotMatched", str(QA["spot_checks_matched"]))
m("popMedDiff", f"{QA['cdc_vs_census_pop_median_diff_pct']:.2f}"); m("popMaxDiff", f"{QA['cdc_vs_census_pop_max_abs_diff_pct']:.2f}")
m("unknownSexCh", f"{QA['unknown_sex_share_chlamydia_pct']:.2f}")
m("largeChanges", str(QA["n_large_year_changes"])); m("highUnknownAge", str(QA["n_high_unknown_age_cells"]))
m("stateSumN", str(QA["state_sum_vs_national_n"])); m("stateSumExact", str(QA["state_sum_vs_national_exact"]))
m("ageSumN", f0(QA["age_sum_n_complete"])); m("ageSumExact", f0(QA["age_sum_exact"]))
m("rateDiffPNinetyFive", f"{QA['rate_diff_p95_abs_pct']:.1f}")
m("suppressedCells", str(QA["n_suppressed_cells_with_count"]))
pp = P[(P.level == "state") & (P.indicator != "congenital_syphilis") & (P.age_group != "unknown")]
m("censusRows", f0(len(pp)))
ua = pd.read_csv(REPO / "data/processed/qa_unknown_age.csv")
m("unkAgeStates", str(ua.geography.nunique()))
lc = pd.read_csv(REPO / "data/processed/qa_large_year_changes.csv")
m("largeChangeStates", str(lc.geography.nunique()))
for ind, k in IK.items():
    for yr, yk in [(2000, "ZeroZero"), (2013, "OneThree"), (2019, "OneNine"), (2022, "TwoTwo"), (2023, "TwoThree"), (2024, "TwoFour")]:
        m(f"nat{k}Cases{yk}", f0(nat(ind, yr)))
        m(f"nat{k}Rate{yk}", f1(nat(ind, yr, "cdc_rate")))
m("natTsCasesTwoFour", f0(nat("total_syphilis", 2024)))
m("psFoldZeroToTwoThree", f1(nat("ps_syphilis", 2023, "cdc_rate") / nat("ps_syphilis", 2000, "cdc_rate")))
m("csFoldOneThreeToTwoFour", f1(nat("congenital_syphilis", 2024) / nat("congenital_syphilis", 2013)))
ps = ST[ST.indicator == "ps_syphilis"].pivot_table(index="geography", columns="year", values="rate_census_per_100k")
ch = ST[ST.indicator == "chlamydia"].pivot_table(index="geography", columns="year", values="rate_census_per_100k")
cs = ST[ST.indicator == "congenital_syphilis"].pivot_table(index="geography", columns="year", values="cases")
m("psStateMedian", f1(ps[2023].median())); m("psStateMin", f1(ps[2023].min())); m("psStateMinName", ps[2023].idxmin())
m("psStateMax", f1(ps[2023].max())); m("psStateMaxName", ps[2023].idxmax())
m("psStatesUp", str(int((ps[2023] > ps[2013]).sum()))); m("psStatesDoubled", str(int((ps[2023] > 2 * ps[2013]).sum())))
m("chStateMedian", f0(ch[2023].median())); m("chStateMin", f0(ch[2023].min())); m("chStateMinName", ch[2023].idxmin())
m("chStateMax", f0(ch[2023].max())); m("chStateMaxName", ch[2023].idxmax())
m("csStatesTwoThree", str(int((cs[2023] > 0).sum()))); m("csStatesOneThree", str(int((cs[2013] > 0).sum())))

# ---- benchmark
m("fcTotal", f0(R["n_forecasts"])); m("fcScored", f0(R["n_scored"])); m("fcScoredPerMethod", f0(R["n_scored_per_method"]))
m("fcBefore", f0(R["n_before_2010"])); m("fcAfter", f0(R["n_after_2023"])); m("fcNoValue", str(R["n_not_scored_no_value"]))
m("perMethodA", f0(R["n_per_method_by_period"]["2010-2019"])); m("perMethodB", f0(R["n_per_method_by_period"]["2020-2021"]))
m("zeroRecords", str(R["zero_records_per_method"])); m("zeroDistinct", str(R["zero_distinct"]))
m("zeroCsShare", f1(R["zero_cs_share_pct"])); m("zeroCsOfCs", f1(R["zero_cs_of_cs_pct"]))
m("errorsMin", str(R["errors_min"])); m("errorsMax", str(R["errors_max"]))
m("medianDiffers", f1(R["share_median_differs_pct"])); m("persMedianAbove", f1(R["pers_median_above_point_pct"]))
for _, r in PP.iterrows():
    k, p = MK[r.method], PK[r.period]
    m(f"rel{k}{p}", f3(r.relative_wis)); m(f"relPooled{k}{p}", f3(r.relative_wis_pooled))
    m(f"mdape{k}{p}", f1(r.mdape)); m(f"mdpe{k}{p}", f1(r.mdpe)); m(f"covNinetyFive{k}{p}", f1(r.coverage95))
    m(f"mdapeMedian{k}{p}", f1(R[f"mdape_median|{r.method}|{r.period}"]))
for _, r in IP.iterrows():
    m(f"rel{MK[r.method]}{IK[r.indicator]}{PK[r.period]}", f3(r.relative_wis))
    m(f"mdape{MK[r.method]}{IK[r.indicator]}{PK[r.period]}", f1(r.mdape))
for per, p in PK.items():
    m(f"persUnder{p}", f1(R[f"pers_under_all|{per}"])); m(f"persUnderPos{p}", f1(R[f"pers_under_pos|{per}"]))
    m(f"persMisses{p}", str(R[f"pers_misses|{per}"])); m(f"persBelow{p}", str(R[f"pers_below|{per}"]))
    m(f"chlWeight{p}", f1(R[f"chl_weight|{per}"])); m(f"csWeight{p}", f1(R[f"cs_weight|{per}"]))
    m(f"recentredVsArchived{p}", f3(R[f"recentred_vs_archived_persistence|{per}"]))
    for ind, k in IK.items():
        m(f"persUnder{k}{p}", f1(R[f"pers_under|{ind}|{per}"]))
        m(f"persCov{k}{p}", f1(R[f"pers_cov95|{ind}|{per}"]))
        m(f"persMiss{k}{p}", str(R[f"pers_miss|{ind}|{per}"])); m(f"persBelow{k}{p}", str(R[f"pers_below|{ind}|{per}"]))
        m(f"recentredCov{k}{p}", f1(R[f"recentred_cov95|{ind}|{per}"])); m(f"recentredBelow{k}{p}", str(R[f"recentred_below|{ind}|{per}"]))
m("persCovFiftyChB", f1(R["pers_cov50|chlamydia|2020-2021"]))
for mt in ["persistence", "mean5", "linear5", "combination"]:
    for h in [1, 3]:
        m(f"cov{MK[mt]}H{'One' if h == 1 else 'Three'}C", f1(R[f"cov95|{mt}|2022-2023|h{h}"]))
m("nIndBelowOne", str(R["n_ind_period_below1"])); m("nIndTotal", str(R["n_ind_period_total"]))
m("nIndBelowOneB", str(R["n_ind_period_below1_2020"])); m("nIndBelowNinetyFive", str(R["n_ind_period_below095"]))
m("persLowestCells", str(R["pers_lowest_cells"]))
m("linEsStatesBetter", str(R["lin_es_2010_states_better"])); m("dampChStatesBetter", str(R["damped_ch_2020_states_better"]))
m("decLinEsWis", f1(R["dec_lin_es_wis"])); m("decPersEsWis", f1(R["dec_pers_es_wis"]))
m("decShareDispersion", f0(R["dec_share_dispersion_gap_pct"])); m("decCombShareDispersion", f0(R["dec_comb_share_dispersion_gap_pct"]))
for mt in ["persistence", "linear5", "combination", "damped"]:
    m(f"upperRatio{MK[mt]}", f1(R[f"upper_ratio_es|{mt}|2010-2019"]))
m("truncLin", str(R["truncated"]["linear5"])); m("truncLog", str(R["truncated"]["loglinear5"])); m("truncDamp", str(R["truncated"]["damped"]))
m("linEsWisOrig", f1(R["lin_es_wis_orig"])); m("linEsWisDiag", f1(R["lin_es_wis_diag"]))
m("linEsCovOrig", f1(R["lin_es_cov_orig"])); m("linEsCovDiag", f1(R["lin_es_cov_diag"]))
for per, p in PK.items():
    m(f"linRelDiag{p}", f3(R[f"lin_rel_diag|{per}"]))
m("mdMaxReturned", f3(R["md_max_change_as_returned"])); m("mdMaxExcluded", f3(R["md_max_change_excluded"]))
m("sFourMeanFiveB", f3(R["s4_mean5_5y_2020"]))
s20 = pd.read_csv(TAB / "S9_2020_2021_by_year.csv").set_index(["method", "period"]).relative_wis
m("relMeanTwentyTwenty", f3(s20.loc[("mean5", 2020)])); m("relMeanTwentyTwentyOne", f3(s20.loc[("mean5", 2021)]))

with open(OUT / "numbers.tex", "w") as f:
    for k, v in M.items():
        v = str(v)
        if v.startswith("-"):
            v = "$-$" + v[1:]
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")

# ---- Table II
ORDER = ["persistence", "mean5", "linear5", "loglinear5", "combination", "damped"]
PER = list(PK)
best_rel = {p: PP[PP.period == p].relative_wis.min() for p in PER}
best_md = {p: PP[PP.period == p].mdape.min() for p in PER}
rows = []
for mt in ORDER:
    cells = []
    for p in PER:
        r = PP[(PP.method == mt) & (PP.period == p)].iloc[0]
        rel = f"{r.relative_wis:.3f}"; md = f"{r.mdape:.1f}"
        rel = f"\\textbf{{{rel}}}" if r.relative_wis == best_rel[p] else rel
        md = f"\\textbf{{{md}}}" if r.mdape == best_md[p] else md
        cells += [rel, md, f"{R[f'mdape_median|{mt}|{p}']:.1f}", f"{r.mdpe:.1f}".replace("-", "$-$"), f"{r.coverage95:.1f}"]
    rows.append(f"\\texttt{{{mt}}} & " + " & ".join(cells) + r" \\")
(TT / "table2_benchmark.tex").write_text("\n".join(rows) + "\n")


# ---- Supplementary tables
def tex_table(df, cols, fmt, path):
    lines = []
    for _, r in df.iterrows():
        cells = []
        for c, fm in zip(cols, fmt):
            v = r[c]
            cells.append(f"\\texttt{{{v}}}" if fm == "tt" else (str(v).replace("-", "--") if fm == "s" else fm.format(v)))
        lines.append(" & ".join(cells) + r" \\")
    (TT / path).write_text("\n".join(lines) + "\n")


def wide_by_period(csv, cols, path, digits="{:.3f}"):
    d = pd.read_csv(TAB / csv)
    d = d[d.method != "persistence"]
    d["method"] = pd.Categorical(d.method, ORDER, ordered=True)
    d = d.sort_values(["method", "period"])
    tex_table(d, ["method", "period"] + cols, ["tt", "s"] + [digits] * len(cols), path)


wide_by_period("S1_maryland.csv", ["primary", "maryland_2021_as_returned", "maryland_excluded"], "S1.tex")
wide_by_period("S2_pooled_vs_equal.csv", ["relative_wis", "relative_wis_pooled"], "S2.tex")
w = pd.read_csv(TAB / "S2_implicit_weights.csv")
tex_table(w, ["period", "chlamydia", "ps_syphilis", "early_syphilis", "congenital_syphilis"], ["s"] + ["{:.1f}"] * 4, "S2b.tex")
wide_by_period("S3_point_window.csv", ["window_3", "window_5", "window_7"], "S3.tex")
wide_by_period("S4_error_window.csv", ["errors_5y", "errors_10y", "errors_15y"], "S4.tex")
d = pd.read_csv(TAB / "S5_point_vs_median_by_period.csv")
d["method"] = pd.Categorical(d.method, ORDER, ordered=True)
tex_table(d.sort_values(["method", "period"]), ["method", "period", "mdape_point", "mdape_median"], ["tt", "s", "{:.1f}", "{:.1f}"], "S5.tex")
wide_by_period("S6_linear5_diag_and_without_early.csv", ["primary", "linear5_zero_errors_dropped", "without_early_syphilis"], "S6.tex")
d = IP[IP.method != "persistence"].copy()
NM = {"chlamydia": "Chlamydia", "ps_syphilis": "P\\&S syphilis", "early_syphilis": "Early syphilis", "congenital_syphilis": "Congenital syphilis"}
rows = []
for ind, nm in NM.items():
    for mt in ORDER[1:]:
        v = [d[(d.method == mt) & (d.indicator == ind) & (d.period == p)].relative_wis.iloc[0] for p in PER]
        rows.append(f"{nm if mt == 'mean5' else ''} & \\texttt{{{mt}}} & " + " & ".join(f"{x:.3f}" for x in v) + r" \\")
    rows.append(r"\addlinespace")
(TT / "S7.tex").write_text("\n".join(rows[:-1]) + "\n")
dec = pd.read_csv(TAB / "S8_wis_decomposition.csv")
dec = dec[dec.period == "2010-2019"].copy()
dec["indicator"] = dec.indicator.map(NM)
dec["method"] = pd.Categorical(dec.method, ORDER, ordered=True)
dec = dec.sort_values(["indicator", "method"])
tex_table(dec, ["indicator", "method", "wis", "dispersion", "overprediction", "underprediction"],
          ["{}", "tt", "{:,.1f}", "{:,.1f}", "{:,.1f}", "{:,.1f}"], "S8.tex")
cd = pd.read_csv(TAB / "S9_coverage_direction.csv")
cd = cd[cd.method == "persistence"].copy()
cc = pd.read_csv(TAB / "S10_recentred_persistence.csv").rename(columns={"coverage95": "cov_c", "below": "below_c"})
cd = cd.merge(cc, on=["indicator", "period"])
cd["indicator"] = cd.indicator.map(NM)
tex_table(cd, ["indicator", "period", "n", "coverage95", "below", "above", "cov_c", "below_c"],
          ["{}", "s", "{:,}", "{:.1f}", "{}", "{}", "{:.1f}", "{}"], "S9.tex")
tr = pd.read_csv(TAB / "S9_truncated_at_zero.csv").rename(columns={"Unnamed: 0": "indicator"})
tr["indicator"] = tr.indicator.map(NM)
tex_table(tr, ["indicator", "linear5", "loglinear5", "damped"], ["{}", "{}", "{}", "{}"], "S10.tex")
y = pd.read_csv(TAB / "S9_2020_2021_by_year.csv")
y = y[y.method != "persistence"].pivot(index="method", columns="period", values="relative_wis").reindex(ORDER[1:]).reset_index()
y.columns = ["method", "y2020", "y2021"]
tex_table(y, ["method", "y2020", "y2021"], ["tt", "{:.3f}", "{:.3f}"], "S11.tex")
print(len(M), "macros;", len(list(TT.iterdir())), "tables")
