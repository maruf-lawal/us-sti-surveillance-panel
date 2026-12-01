#!/usr/bin/env bash
# Rebuild the panel from scratch: download, build, check, draw figures.
set -euo pipefail
cd "$(dirname "$0")"
python code/01_fetch.py
python code/02_build.py
python code/03_qa.py
python code/04_figures.py
