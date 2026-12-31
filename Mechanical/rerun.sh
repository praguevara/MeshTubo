#!/usr/bin/env bash
# Run this script from any working directory. Supply the actual KiCad board via PCB if moved.
set -euo pipefail
cd "$(dirname "$0")"
python rf_check.py "${PCB:-../design/Node.kicad_pcb}" |tee RF-check.log
(
 cd carrier
 python build.py
 python interface.py "${PCB:-../../design/Node.kicad_pcb}" | tee interface.log
 python verify.py
 python corners.py |tee corners.log
 python keycheck.py |tee keycheck.log
)
(cd jig && python verify.py |tee fit.log && python gauges.py |tee gauges.log)
mkdir -p mount/internal mount/review
cp carrier/print/*.stl mount/internal/
(cd mount && bash sweep.sh |tee batch.log)
