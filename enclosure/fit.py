"""Checks the real v1.0 board, its plugs and its cables inside the pipe. Run check.py first. Needs KiCad 10."""
import subprocess, tempfile, math, numpy as np, trimesh
from scipy.interpolate import CubicSpline
from trimesh.creation import cylinder, box

def cyl(d, h, x=0, y=0, z=0):
    m = cylinder(radius=d/2, height=h, sections=120); m.apply_translation([x, y, z+h/2]); return m
def block(x0, x1, y0, y1, z0, z1):
    m = box([x1-x0, y1-y0, z1-z0]); m.apply_translation([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]); return m
def pipe(bore, hole=0):
    m = trimesh.boolean.difference([cyl(32, 500), cyl(bore, 512, z=-6)], engine='manifold')
    if not hole: return m
    h = cylinder(radius=hole/2, height=30, sections=96, transform=trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    h.apply_translation([0, 20, HOLE]); return trimesh.boolean.difference([m, h], engine='manifold')
def hit(a, b): return trimesh.boolean.intersection([a, b], engine='manifold').volume
bad = 0
def ok(text, good):
    global bad; bad += not good; print('PASS' if good else 'FAIL', text)

HOLE, BASE, BACK = 89, 96.8, -3.0          # cable hole, plug end of the board, back face of the board
holder = trimesh.load('print/holder-21700.stl')
panel_holder = trimesh.load('print/panel-holder-165x65.stl'); panel_holder.apply_translation([0, 0, 38])

print('NOTE 32 mm drainage pipe has 3 mm walls (26 mm bore): the holder overlaps it by %.0f mm3, so it does not fit' % hit(pipe(26), holder))
for bore in (27.2, 28.8): ok(f'21700 holder in a {bore} mm bore', hit(pipe(bore), holder) < .05)

with tempfile.TemporaryDirectory() as d:
    subprocess.run(['kicad-cli', 'pcb', 'export', 'stl', '--subst-models', '-f', '-o', d+'/b.stl', '../board/MeshTubo.kicad_pcb'], check=True, capture_output=True)
    v = trimesh.load(d+'/b.stl').vertices
# KiCad gives x right, y up, z out of the front, with 0 at the board's back copper
P = np.c_[v[:, 0]-110, v[:, 2]+BACK, -100-v[:, 1]+BASE]
r = np.hypot(P[:, 0], P[:, 1]).max()
ok(f'real board with every part: {13.6-r:.1f} mm to spare in a 27.2 mm bore', r < 13.6-.5)
near = P[P[:, 2] < BASE+20]; near = near[holder.contains(near)]    # points resting on a face have depth 0
ok('real board rests on the holder without cutting into it', len(near) == 0 or trimesh.proximity.signed_distance(holder, near).max() < .01)

face = BACK+1.6                              # front of the board. Plug sizes are from the JST XH and PH drawings
for name, q in (('panel plug XHP-2', block(-9.25, -1.95, face+.3, face+6, BASE-3.3, BASE+4.4)),
                ('cell plug PHR-2', block(3.45, 9.25, face+.2, face+4.7, BASE-2.5, BASE+3.5))):
    ok(f'{name} clears the holder and a 27.2 mm bore', hit(q, holder) < .05 and hit(q, pipe(27.2)) < .05)

def cable(name, pts, d, bore):
    q = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    c = CubicSpline(t, q)(np.linspace(0, t[-1], 80))
    gap = {n: -trimesh.proximity.signed_distance(m, c).max()-d/2 for n, m in (('pipe', pipe(bore, 7)), ('holder', holder), ('panel holder', panel_holder))}
    ok(f'{name}, {bore} mm bore: gaps ' + ', '.join(f'{n} {g:.1f}' for n, g in gap.items()), min(gap.values()) > 0)
for bore in (27.2, 28.8):
    cable('panel wire + 1.7 mm', [(-4.35, 1.4, 93.4), (-3.55, 2.2, 91.2), (.9, 8, 89.3), (1, 14, 89), (1, 24, 89)], 1.7, bore)
    cable('panel wire - 1.7 mm', [(-6.85, 1.4, 93.4), (-6.05, 2.2, 91.2), (-.9, 8, 89.3), (-1, 14, 89), (-1, 24, 89)], 1.7, bore)
    cable('whole 5.5 mm panel cable', [(-5.6, 1.4, 93.4), (-4.5, 3, 90.9), (-.5, 8, 89.2), (0, 14, 89), (0, 24, 89)], 5.5, bore)
print(f'NOTE the panel plug is {math.hypot(7.3, 5.7):.1f} mm across its corners and cannot pass the 7 mm hole')
print('All fits pass.' if not bad else f'{bad} FAILED'); raise SystemExit(bad > 0)
