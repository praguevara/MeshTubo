#!/bin/bash
# Needs KiCad 10 and Python with sexpdata, shapely 2 and gerbonara. Exports the factory files, then checks them.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p fab/plots; rm -f fab/plots/*
kicad-cli sch erc MT3.kicad_sch --severity-all --exit-code-violations -o fab/erc.txt
kicad-cli pcb drc MT3.kicad_pcb --schematic-parity --refill-zones --severity-all --exit-code-violations -o fab/drc.txt
kicad-cli sch export netlist --format kicadxml MT3.kicad_sch -o fab/net.xml
kicad-cli pcb export pos --format csv --units mm --smd-only -o fab/placements.csv MT3.kicad_pcb
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o fab/plots/ MT3.kicad_pcb
kicad-cli pcb export drill -o fab/plots/ MT3.kicad_pcb
python3 check.py | tee fab/verification.txt
