"""Builds the PDF manual. Needs Chrome, pypdf and the winter results."""
import csv, subprocess, tempfile, pathlib, shutil
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
here = pathlib.Path(__file__).resolve().parent
rows = [r for r in csv.DictReader(open(here/'../Solar/v1/results.csv')) if r['case'] == '1.5 W panel, 11 mA' and r['light'] == '1.0']
rows.sort(key=lambda r: -int(r['lowest_charge_pct']))
name = {'A Coruna': 'A Coruña'}; svg = ''
for i, r in enumerate(rows):
    y, w = 4+i*21, int(r['lowest_charge_pct'])*5.2
    svg += f'<text x="92" y="{y+11}" text-anchor="end">{name.get(r["site"], r["site"])}</text><path d="M100 {y}h{max(w-3,1):.0f}q3 0 3 3v9q0 3-3 3h-{max(w-3,1):.0f}z" fill="#257de0"/><text x="{106+w:.0f}" y="{y+11}" font-weight="600">{r["lowest_charge_pct"]} %</text>'
chart = f'<svg viewBox="0 0 700 {8+21*len(rows)}" font-family="Inter" font-size="11.5" fill="#1c2024"><path d="M100 0V{4+21*len(rows)}" stroke="#aab1b8"/>{svg}</svg>'
html = (here/'manual.html').read_text().replace('@CHART@', chart)
page = here/'_build.html'; page.write_text(html)
try:
    with tempfile.TemporaryDirectory() as d:
        chrome = shutil.which('google-chrome') or shutil.which('chromium')
        subprocess.run([chrome, '--headless', '--no-sandbox', '--no-pdf-header-footer', f'--user-data-dir={d}/p', f'--print-to-pdf={d}/m.pdf', page.as_uri()], check=True, capture_output=True, timeout=90)
        out = PdfWriter(clone_from=f'{d}/m.pdf')
        for p in PdfReader(here/'../MT3/Schematic.pdf').pages: out.add_page(p)
        out.add_metadata({'/Title': 'MeshTubo v1.0 technical manual'}); out.compress_identical_objects()
        out.write(here/'MeshTubo-v1.0-manual.pdf'); print(len(out.pages), 'pages')
finally: page.unlink()
