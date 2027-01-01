"""Exports the pull-out frame and checks it with the real v1.0 board, cells, plugs, wires, antenna and pipe. Needs OpenSCAD and KiCad 10."""
import subprocess, tempfile, math, numpy as np, trimesh
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import CubicSpline
from trimesh.creation import cylinder, box
def cyl(d, h, x=0, y=0, z=0):
    m = cylinder(radius=d/2, height=h, sections=120); m.apply_translation([x, y, z+h/2]); return m
def block(x0, x1, y0, y1, z0, z1):
    m = box([x1-x0, y1-y0, z1-z0]); m.apply_translation([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]); return m
def at(m, x=0, y=0, z=0): m = m.copy(); m.apply_translation([x, y, z]); return m
def cut(a, *b): return trimesh.boolean.difference([a, *b], engine='manifold')
def hit(a, b): return trimesh.boolean.intersection([a, b], engine='manifold').volume
def pipe(bore): return cut(cyl(32, 500), cyl(bore, 512, z=-6))
bad = 0
def ok(text, good):
    global bad; bad += not good; print('PASS' if good else 'FAIL', text)

NAMES = ('battery', 'tray', 'mast', 'ring', 'tipring'); BASE, BACK, REACH, FEED = 96.8, -3.0, 14.1, 424
with tempfile.TemporaryDirectory() as d:
    def export(a):
        n, p = a; f = f'print/frame-{n}.stl' if p else f'{d}/{n}.stl'
        r = subprocess.run(['openscad', '-D', f'part="{n}"', '-D', f'print={"true" if p else "false"}', '-o', f, 'Frame.scad'], capture_output=True, text=True)
        assert r.returncode == 0 and 'WARNING' not in r.stderr, r.stderr
        return trimesh.load(f)
    with ThreadPoolExecutor(4) as e:
        L = list(e.map(export, [(n, p) for p in (0, 1) for n in NAMES]))
        subprocess.run(['kicad-cli', 'pcb', 'export', 'stl', '--subst-models', '-f', '-o', d+'/b.stl', '../board/MeshTubo.kicad_pcb'], check=True, capture_output=True)
    v = trimesh.load(d+'/b.stl').vertices
M, S = dict(zip(NAMES, L)), dict(zip(NAMES, L[5:]))
for n, m in S.items():
    ok(f'{n}: one closed body, {m.volume*1.27e-3:.1f} g, {"x".join(f"{q:.0f}" for q in m.extents)} mm as printed', m.is_watertight and len(m.split()) == 1 and abs(m.bounds[0][2]) < .02)
    bed = m.area_faces[(m.face_normals[:, 2] < -.99) & (m.triangles_center[:, 2] < .05)].sum()
    over = m.area_faces[(m.face_normals[:, 2] < -.75) & (m.triangles_center[:, 2] > .3)].sum()
    print(f'     bed contact {bed:.0f} mm2, overhang flatter than 45 degrees {over:.0f} mm2')
B, T, A = M['battery'], M['tray'], M['mast']
ok('the three main parts mate without overlap', max(hit(B, T), hit(T, A), hit(B, A)) < .02)

def arms(m, z0, z1): return trimesh.boolean.intersection([m, trimesh.util.concatenate([block(4.8, 7.6, -9.55, -6.35, z0, z1), block(-7.6, -4.8, -9.55, -6.35, z0, z1)])], engine='manifold')
for n, a, b, z in (('battery clip and tray', T, B, 87.1), ('tray and mast', A, T, 175.5)):
    s = [hit(at(a, z=q), b) for q in (0, .6, 1)]; ok(f'buckle between {n} is free when closed and locks when pulled', s[0] < .02 and s[1] > .5 and s[2] > 1.5)
    tip = arms(a, z, z+4); sq = trimesh.util.concatenate([at(q, x=-1.05*np.sign(q.centroid[0])) for q in tip.split()])
    rail = trimesh.boolean.intersection([a, block(-3.75, 3.75, -9.6, -6.3, z, z+4)], engine='manifold')
    ok(f'  squeezed 1.05 mm, both arms leave the windows and miss the rail', max(hit(at(sq, z=q), b) for q in (0, 1, 3, 5)) < .02 and hit(sq, rail) < .02)

# Everything beyond r = 12.75 must belong to a finger, which bends inward
core = {n: trimesh.boolean.intersection([M[n], cyl(25.5, 600, z=-5)], engine='manifold') for n in ('battery', 'tray', 'mast')}
for n in core:
    out = M[n].vertices[np.hypot(*M[n].vertices[:, :2].T) > 12.75]; ang = np.degrees(np.arctan2(out[:, 1], out[:, 0]))
    good = all(min(abs(a-q) for q in ((0, 180, -180) if n == 'battery' else (12, 168))) < 12 for a in ang)
    ok(f'{n}: only fingers reach past 12.75 mm ({len(out)} points)', good)
for bore in (25.9, 27.2, 28):       # 25.9: thickest wall the standard allows, on an oval pipe
    ok(f'rigid parts clear a {bore} mm bore, fingers bend {max(0, REACH-bore/2):.1f} mm', max(hit(pipe(bore), m) for m in core.values()) < .02)
for bore, cell in ((26.2, 21.0), (27.2, 21.7)):      # the free tip moves 1.33 times as far as the crest, which sits at 82 % of the length
    tipin = 12.7-.9-1.33*max(0, REACH-bore/2); ok(f'finger tips in a {bore} mm bore reach {tipin:.2f} mm, clear of the board edge at 10.1', tipin > 10.1)
    print(f'     and {tipin-cell/2:+.2f} mm from a {cell} mm cell')
cap = at(trimesh.load('print/cap-bottom.stl'), z=-16.4); ok('foot stands on the bottom cap', hit(cap, B) < .02 and hit(cap, at(B, z=-.3)) > 5)

for dia in (21.0, 21.4, 21.7):
    for ln in (70.2, 73.5): ok(f'cell {dia} x {ln} mm fits the clip', hit(cyl(dia, ln, z=10.5), B)+hit(cyl(dia, ln, z=10.5), T) < .02)
print(f'     opening between the clip arms {2*math.sqrt(10.95**2-4.2**2):.1f} mm, so a 21.2 mm cell snaps in')

P = np.c_[v[:, 0]-110, v[:, 2]+BACK, -100-v[:, 1]+BASE]
def deep(m, q):
    q = q[np.all((q > m.bounds[0]-.1) & (q < m.bounds[1]+.1), 1)]; q = q[m.contains(q)] if len(q) else q
    return max(0, trimesh.proximity.signed_distance(m, q).max()) if len(q) else 0
for n, m in (('battery', B), ('tray', T), ('mast', A)): ok(f'real board clears the {n}: deepest contact {deep(m, P):.2f} mm', deep(m, P) < .02)
pcb = block(-10, 10, BACK, BACK+1.6, BASE, BASE+100)
ok('board body clears all three', max(hit(pcb, m) for m in (B, T, A)) < .02)
for t, dy, dz in (('up more than 0.8 mm', 0, .8), ('forward', .4, 0), ('back', -.4, 0), ('down', 0, -.4)):
    ok(f'board cannot move {t}', sum(hit(at(pcb, y=dy, z=dz), m) for m in (B, T, A)) > .05)
ok('board cannot move sideways', min(sum(hit(at(pcb, x=s), m) for m in (B, T, A)) for s in (-.5, .5)) > .05)
way = [(0, y, 1.7) for y in (12, 9, 6, 3, 1.5, .5, 0)]+[(0, 0, z) for z in (1.2, .6, 0)]
ok('board goes in from the front, then down into its slot, before the mast is on', max(max(hit(at(pcb, *w), m), deep(m, P+w)) for w in way for m in (B, T)) < .05)
solid = cut(A, block(4.8, 7.6, -9.6, -6.3, 170, 197.4), block(-7.6, -4.8, -9.6, -6.3, 170, 197.4))      # without the spring arms, tested above
ok('mast slides in from above with the board in place', max(max(hit(at(solid, z=z), pcb), hit(at(solid, z=z), T)) for z in (26, 20, 12, 8, 4, 2, 1, .5)) < .05)

big = block(-10.1, 10.1, BACK-.08, BACK+1.68, BASE, BASE+100.2)
ok('largest board JLCPCB may deliver, 100.2 x 20.2 x 1.76 mm, still fits', max(hit(big, m) for m in (B, T, A)) < .02)
nob = lambda m, z: cut(m, block(-7.7, -4.6, -9.6, -6.3, z-1, z+22), block(4.6, 7.7, -9.6, -6.3, z-1, z+22))       # without its spring arms
g = [hit(at(nob(a, z), x=x, y=y), b) for a, b, z in ((T, B, 87.1), (A, T, 175.5)) for x, y in ((.2, 0), (-.2, 0), (0, .2), (0, -.2))]
ok(f'both buckles have 0.2 mm of room on every side for printing error', max(g) < .05)
def narrow(m):                      # smallest gap between separate islands of one printed part, 0.4 mm steps
    r = 9
    for z in np.arange(.3, m.extents[2], .8):
        q = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        P = q.to_2D()[0].polygons_full if q else []
        r = min([r]+[a.distance(b) for i, a in enumerate(P) for b in P[i+1:]])
    return r
for n, m in S.items(): w = narrow(m); ok(f'{n}: ' + ('one piece in every layer' if w == 9 else f'moving parts print {w:.2f} mm apart'), w > .4)
face = BACK+1.6
for n, q in (('panel plug', block(-9.25, -1.95, face+.3, face+6, BASE-3.3, BASE+4.4)), ('cell plug', block(3.45, 9.25, face+.2, face+4.7, BASE-2.5, BASE+3.5))):
    ok(f'{n} clears the frame and a 26.2 mm bore', max(hit(q, m) for m in (B, T, pipe(26.2))) < .05)
cell = cyl(21.4, 70.2, z=10.5)
def cable(n, pts, d, bore, obs):
    q = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; c = CubicSpline(t, q)(np.linspace(0, t[-1], 80))
    g = {k: -trimesh.proximity.signed_distance(m, c).max()-d/2 for k, m in obs.items()}; g['pipe'] = bore/2-np.hypot(*c[:, :2].T).max()-d/2
    ok(f'{n}, {bore} mm bore: gaps '+', '.join(f'{k} {x:.1f}' for k, x in g.items()), min(g.values()) > 0)
for bore in (26.2, 27.2):
    for s, x in (('+', -4.35), ('-', -6.85)): cable(f'panel wire {s} to the cable hole', [(x, 1.4, 93.4), (x+.8, 2.2, 91.2), (1 if s == '+' else -1, 8, 89.3), (1 if s == '+' else -1, 11.4, 89)], 1.7, bore, dict(clip=B, tray=T))
    y = bore/2-1.05; cable('1.7 mm wire along the cell', [(1, y, z) for z in (88, 70, 50, 30, 12)], 1.7, bore, dict(clip=B, cell=cell))

# ---- mounts: panel in its rigid holder, 15 degrees off upright. Pipe tied to a post, or on standoffs beside a mast
def Rx(m, deg, x=0, y=0, z=0): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0])); return at(m, x=x, y=y, z=z)
def band(a, b, z, h, t):            # tie pulled tight round two outlines
    from shapely.geometry import MultiPoint
    o = MultiPoint(np.vstack([a, b])).convex_hull; m = trimesh.creation.extrude_polygon(o.buffer(t).difference(o.buffer(.05)), h); m.apply_translation([0, 0, z]); return m
ring = lambda r, y=0: np.c_[r*np.cos(np.linspace(0, 6.28, 90)), y+r*np.sin(np.linspace(0, 6.28, 90))]
outer = cut(cyl(32, 500), Rx(cylinder(radius=3.5, height=30), 90, 0, 20, 89))
Z = 38                              # holder base above the pipe end
for name, L, W in (('165x65', 165, 65), ('136x110', 136, 110)):
    H = at(trimesh.load(f'print/panel-holder-{name}.stl'), z=Z); top = H.bounds[1][2]; a = math.radians(15); y = 21+L*math.sin(a)
    def panel(l, w, th, out=.3, up=.1, side=0): return Rx(block(-w/2+side, w/2+side, out, out+th, up, l+up), 15, 0, y, Z+3)
    for l, w, th in ((L, W, 2.0), (L, W, 3.0), (L+.5, W+.5, 3.2)): ok(f'{name} holder: a {l} x {w} x {th} mm panel fits, with 0.2 mm to spare behind', hit(panel(l, w, th, .2), H) < .05)
    q = panel(L, W, 3); ok('     panel cannot go forward, back, sideways or down', min(hit(panel(L, W, 3, 1.5), H), hit(panel(L, W, 3, -.5), H), hit(panel(L, W, 3, side=1), H), hit(panel(L, W, 3, up=-.5), H)) > 5)
    ok('     slides in from the top', max(hit(panel(L, W, 3, up=u), H) for u in (20, 60, 120)) < .05)
    own = [band(ring(16), np.array([(x, y) for x in (-14.5, 14.5) for y in (20.5, 21.8)]), z, 7.6, 1.2) for z in (Z+8, top-34.5)]
    ok('     touches neither pipe nor cable hole. Two 7.6 mm ties pass the slots without touching the panel', hit(H, outer) < .05 and hit(H, Rx(cylinder(radius=3.3, height=16), 90, 0, 16, 89)) < .05 and max(hit(t, o) for t in own for o in (q, outer)) < 3)
    for z in (Z+8, top-34.5): ok('     tie path through both ribs is open', hit(block(-40, 40, 20.3, 23, z, z+7.6), H) < .05)
    for d in (25, 40, 65, 100):
        post = cyl(d, 750, y=-18-d/2, z=-530); ties = [band(ring(16), ring(d/2, -18-d/2), z, 7.6, 1.6) for z in (26, 204)]
        ok(f'     tied to a {d} mm post that ends at 220 mm, with 2 mm of rubber: all clear', max(hit(t, o) for t in ties+[post] for o in (q, cap, outer, H, *own)) < 3)
    S = trimesh.load('print/standoff.stl'); st = [at(S, z=z) for z in (20, 197)]; tie = [band(ring(16), np.array([(x, y) for x in (-13, 13) for y in (-22, -10)]), z, 7.6, 1.5) for z in (26, 203.5)]
    ok('     on standoffs beside a tall mast: all clear', max(hit(t, o) for t in tie for o in (q, cap, H, *own)) < .5 and max(hit(o, r) for o in st for r in (q, cap, H, *own)) < .5)

coax = cyl(1.8, 200, z=FEED-200); sleeve = cut(cyl(8, 82, z=342), cyl(7, 90, z=340))
ok('antenna tube and coax sit in the mast', hit(sleeve, A) < .02 and hit(coax, A) < .02)
R, W = M['ring'], M['tipring']
ok('rings fit the antenna tube, the tip ring fits a 2 mm wire', hit(R, cyl(7.85, 82, z=342)) < .02 and hit(W, cyl(2.3, 73, z=FEED)) < .02)
tie = cut(block(-5.9, 5.9, -9.5, 4.9, 347.5, 350), block(-5.1, 5.1, -8.6, 4.1, 347, 351))
ok('a 2.5 mm cable tie sits in its groove around the antenna tube and stays inside a 26.2 mm bore', hit(tie, A) < .02 and hit(tie, sleeve) < .02 and hit(tie, pipe(26.2)) < .02)
ok('nothing printed touches the last 37 mm of the antenna wire', max(m.bounds[1][2] for m in M.values()) <= 460.1)
mid = sum(m.volume for m in M.values())*1.27e-3
print(f'NOTE whole frame {mid:.0f} g of solid PETG. It reaches {A.bounds[1][2]:.0f} mm, the antenna tip {FEED+73} mm')
print('All fits pass.' if not bad else f'{bad} FAILED'); raise SystemExit(bad > 0)
