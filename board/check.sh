#!/bin/bash
# Checks the board and exports its factory files into checks/. Needs KiCad 10, poppler and Python with sexpdata, shapely 2 and gerbonara.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p checks/plots; rm -f checks/plots/*
kicad-cli sch erc MeshTubo.kicad_sch --severity-all --exit-code-violations -o checks/erc.txt
kicad-cli pcb drc MeshTubo.kicad_pcb --schematic-parity --refill-zones --severity-all --exit-code-violations -o checks/drc.txt
kicad-cli sch export netlist --format kicadxml MeshTubo.kicad_sch -o checks/net.xml
sed -i "s|$PWD/||" checks/net.xml
kicad-cli pcb export pos --format csv --units mm --smd-only -o checks/placements.csv MeshTubo.kicad_pcb
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o checks/plots/ MeshTubo.kicad_pcb
kicad-cli pcb export drill -o checks/plots/ MeshTubo.kicad_pcb
kicad-cli sch export pdf MeshTubo.kicad_sch -o schematic.pdf
pdftoppm -r 170 -png -singlefile schematic.pdf schematic
python3 check.py | tee checks/verification.txt
