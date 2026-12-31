set -eu
cd "$(dirname "$0")"
for dims in "136 110 3" "130 104 2.5" "142 116 3.5" "142 104 3.5" "130 116 2.5" "130 104 3.5" "142 116 2.5" "142 104 2.5" "130 116 3.5";do echo "$dims";done |xargs -P 2 -n 3 sh -c 'python fit_panel.py "$@" 3.2' sh
cp -r sizes/136x110x3/{geometry,print} .
python verify.py >review/fit.log
python material.py >review/material.log
mkdir -p review/panels
for d in sizes/*; do cp "$d/verify.log" "review/panels/$(basename "$d").log"; done
