# Manuscript reproduction

Scripts that regenerate every number, table and figure reported in the manuscript

> Lawal M. An open state-level panel and forecast benchmark for reported syphilis and chlamydia in the United States.

and its supplementary material, from the archived panel (version 1.1.0) and benchmark (version 1.1.0) files in this repository.

```bash
pip install -r requirements.txt      # exact versions
python manuscript/reproduce_all.py
```

| Script | What it does |
|---|---|
| `variants.py` | Forecasts under alternative settings for the sensitivity analyses. Its default settings are checked to reproduce the archived benchmark forecasts exactly before any variant is used. |
| `analyses.py` | Every result in the text and supplement: point forecast versus forecast median, underprediction, coverage and its direction, recentred intervals, pooled versus equal-weight scores, Maryland 2021, point-forecast window (3, 5, 7 years), error window (5, 10, 15 years), `linear5` without its zero-forecast errors, results without early syphilis, upper-limit ratios, WIS decomposition, forecasts truncated at zero, state counts, 2020 and 2021 separately. Writes `outputs/tables/*.csv` and `outputs/results.json`. |
| `figures.py` | Figures 1–4 and Supplementary Figure S1 (`outputs/figures/`). |
| `make_numbers.py` | `outputs/numbers.tex` (one LaTeX macro per number quoted in the text) and the LaTeX tables in `outputs/tables_tex/`. |

All analyses beyond the archived benchmark results are sensitivity or diagnostic analyses reported in the supplement; none changes the benchmark's forecasts or scores. Runtime is about two minutes.
