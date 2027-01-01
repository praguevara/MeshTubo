"""Builds the PDF manual. Needs Chrome or Chromium, and pypdf. The pictures and the sun results come from the other folders."""
import csv, subprocess, tempfile, pathlib, shutil
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
here = pathlib.Path(__file__).resolve().parent; root = here.parent.parent
rows = [r for r in csv.DictReader(open(root/'simulations/solar/year.csv')) if r['panel'] == '1.5 W' and r['tilt'] == '75' and r['facing'] == 'S' and r['light'] == '1.0']
rows.sort(key=lambda r: -int(r['lowest_charge_pct']))
name = {'A Coruna': 'A Coruña'}; svg = ''
for i, r in enumerate(rows):
    y, w = 4+i*21, int(r['lowest_charge_pct'])*5.2
    svg += f'<text x="92" y="{y+11}" text-anchor="end">{name.get(r["site"], r["site"])}</text><path d="M100 {y}h{max(w-3,1):.0f}q3 0 3 3v9q0 3-3 3h-{max(w-3,1):.0f}z" fill="#257de0"/><text x="{106+w:.0f}" y="{y+11}" font-weight="600">{r["lowest_charge_pct"]} %</text>'
chart = f'<svg viewBox="0 0 700 {8+21*len(rows)}" font-family="Inter" font-size="11.5" fill="#1c2024"><path d="M100 0V{4+21*len(rows)}" stroke="#aab1b8"/>{svg}</svg>'
year = {(r['panel'], r['site'], r['light']): int(r['years_with_outage']) for r in csv.DictReader(open(root/'simulations/solar/year.csv')) if r['tilt'] == '75' and r['facing'] == 'S'}
cols = [('1.5 W', '1.0'), ('1.5 W', '0.7'), ('1.5 W', '0.5'), ('2 W', '0.7'), ('2 W', '0.5'), ('2 W', '0.35')]
table = '<table><tr><th>Years with an outage, out of ten</th>'+''.join(f'<th class="n">{p}, {"open sky" if l == "1.0" else f"{float(l)*100:.0f} % light"}</th>' for p, l in cols)+'</tr>'
for sites in (['Madrid', 'Lleida', 'Barcelona', 'Valencia', 'Sevilla'], ['Burgos'], ['A Coruna'], ['Lugo'], ['Navacerrada']):
    table += f'<tr><td>{", ".join(name.get(s, s) for s in sites)}</td>'+''.join(f'<td class="n">{max(year[p, s, l] for s in sites)}</td>' for p, l in cols)+'</tr>'
html = (here/'manual.html').read_text().replace('@CHART@', chart).replace('@SUNTABLE@', table+'</table>')
page = here/'_build.html'; page.write_text(html)
try:
    with tempfile.TemporaryDirectory() as d:
        chrome = shutil.which('google-chrome') or shutil.which('chromium') or '/opt/pw-browsers/chromium'
        subprocess.run([chrome, '--headless', '--no-sandbox', '--no-pdf-header-footer', f'--user-data-dir={d}/p', f'--print-to-pdf={d}/m.pdf', page.as_uri()], check=True, capture_output=True, timeout=90)
        out = PdfWriter(clone_from=f'{d}/m.pdf')
        for p in PdfReader(root/'board/schematic.pdf').pages: out.add_page(p)
        out.add_metadata({'/Title': 'MeshTubo v1.0 technical manual'}); out.compress_identical_objects()
        out.write(root/'docs/MeshTubo-v1.0-manual.pdf'); print(len(out.pages), 'pages')
finally: page.unlink()
