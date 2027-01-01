#!/bin/bash
# Runs everything, about 45 minutes. Needs KiCad 10's Python, openEMS, and: numpy matplotlib shapely PyNEC
# The fast part is only: python3 sweep.py; python3 post.py; python3 plots.py
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p results
python3 copper.py
python3 cases.py
python3 bluetooth.py
python3 sweep.py
python3 post.py
python3 plots.py
