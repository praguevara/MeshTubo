#!/bin/bash
# Runs every step in order. Needs KiCad 10's Python, ngspice, openEMS, and: numpy scipy matplotlib pillow PyNEC
# The openEMS step takes about 5 minutes per case.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); mkdir -p "$S/results/em"; cd "$S/results"
python3 $S/geom.py | tee geom.log
python3 $S/field2d.py | tee field2d.log
python3 $S/spice_si.py | tee spice.log
python3 $S/spice_ctrl.py
for c in whip whip_tx_cable whip_noplane dip; do python3 $S/fdtd.py $c; done
python3 $S/nec.py | tee nec.log
python3 $S/nec_emi.py | tee nec_emi.log
python3 $S/analyse.py | tee analyse.log
