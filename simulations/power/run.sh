#!/bin/bash
# Runs every step in order. Needs KiCad 10's Python, ngspice, and: numpy scipy pyamg matplotlib pillow
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p results
for s in geom dcdrop tline pdn tran slow thermal throttle plots; do echo "## $s"; python3 $s.py; done | tee results/log.txt
