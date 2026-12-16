#!/usr/bin/env python3
"""reproduce_all.py - Regenerate every number, table and figure in the manuscript and supplement.

Run from the repository root after building the panel and benchmark (or with the archived files):
    python manuscript/reproduce_all.py
Outputs go to manuscript/outputs/.
"""
import pathlib
import runpy

HERE = pathlib.Path(__file__).resolve().parent
for script in ["analyses.py", "figures.py", "make_numbers.py"]:
    print(f"--- {script}")
    runpy.run_path(str(HERE / script), run_name="__main__")
