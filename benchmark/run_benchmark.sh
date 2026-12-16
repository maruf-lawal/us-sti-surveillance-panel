#!/usr/bin/env bash
# Rebuild the benchmark: regenerate the forecasts (checked against the archived file,
# which is not overwritten), score them, write tables and figures, and run the
# future-data check.
set -euo pipefail
cd "$(dirname "$0")/code"
python b1_baselines.py
python b2_score.py
python b3_report.py
python check_no_future_data.py
