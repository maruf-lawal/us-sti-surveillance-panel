#!/usr/bin/env bash
# Rebuild the benchmark from the panel: baseline forecasts, scores, tables and figures.
set -euo pipefail
cd "$(dirname "$0")/code"
python b1_baselines.py
python b2_score.py
python b3_report.py
