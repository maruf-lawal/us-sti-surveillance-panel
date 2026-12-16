#!/usr/bin/env bash
# Rebuild the panel from the archived raw files: build, check, draw figures.
#   ./run_all.sh              rebuild from data/raw (reproduces this release)
#   ./run_all.sh --download   download every input again first (results may differ:
#                             AtlasPlus is revised over time)
set -euo pipefail
cd "$(dirname "$0")"
if [[ "${1:-}" == "--download" ]]; then
  python code/01_fetch.py
fi
python code/02_build.py
python code/03_qa.py
python code/04_figures.py
