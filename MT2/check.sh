#!/bin/bash
# Needs KiCad 10 and Python with sexpdata, shapely 2 and gerbonara.
set -euo pipefail
cd "$(dirname "$0")"
kicad-cli sch erc Node.kicad_sch --exit-code-violations -o fab/erc.txt
kicad-cli pcb drc Node.kicad_pcb --schematic-parity --refill-zones --exit-code-violations -o fab/drc.txt
rm -f fab/plots/*
kicad-cli sch export netlist --format kicadxml Node.kicad_sch -o fab/net.xml
kicad-cli pcb export pos --format csv --units mm --smd-only -o fab/placements.csv Node.kicad_pcb
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o fab/plots/ Node.kicad_pcb
kicad-cli pcb export drill -o fab/plots/ Node.kicad_pcb
python3 fab/verify.py | tee fab/verification.txt
