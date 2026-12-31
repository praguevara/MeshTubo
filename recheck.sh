#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
kicad-cli sch erc design/Node.kicad_sch --exit-code-violations -o Engineering/erc.txt
kicad-cli pcb drc design/Node.kicad_pcb --schematic-parity --refill-zones --exit-code-violations -o Engineering/drc.txt
python Engineering/compare_exports.py >Engineering/exports.log
python Engineering/verify.py >Engineering/verification.txt
python Engineering/kelvin.py >Engineering/kelvin.log
python Power/screen.py > Power/screen.log
python Power/board_check.py design/Node.kicad_pcb > Power/board_check.log
(cd Firmware && bash run.sh > results.txt && python tests/check_pins.py ../Engineering/net.xml > pins-test.log)
(cd Mechanical; python rf_check.py > RF-check.log)
(cd Mechanical/carrier && python interface.py ../../design/Node.kicad_pcb >interface.log && python verify.py > verify-current.log && python corners.py > corners.log && python keycheck.py >keycheck.log)
(cd Engineering/si && python extract.py && python compare.py >si.log)
python Audit/reconcile.py > Audit/reconciliation.log
echo 'All digital rechecks completed.'
