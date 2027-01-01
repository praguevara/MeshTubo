#!/usr/bin/env python3
"""Pictures of the finished node and the Blender scene behind them. 1 Blender unit = 1 mm, axes as in ../enclosure/Tube.scad.

  python3 render.py                                   every picture, at full size
  python3 render.py --only board,post --scale 0.3     quick look
  python3 render.py --only scene                      only scene.blend, with one scene per picture

Needs KiCad 10, OpenSCAD and a Python with bpy 4 or newer. The board and the printed parts come from ../board and ../enclosure/print."""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
NAMES = ['board', 'board-back', 'inside', 'inside-electronics', 'frame', 'post', 'mast', 'panel-holder', 'cap-open', 'cap-shut', 'buckle-open', 'buckle-shut']
A = argparse.ArgumentParser()
A.add_argument('--only', default=','.join(NAMES)+',scene')
A.add_argument('--out', default=HERE)
A.add_argument('--scale', type=float, default=1)
A.add_argument('--samples', type=int, default=32)
A.add_argument('--threads', type=int, default=4)
A.add_argument('--kicad-python', default='/usr/bin/python3', help='a Python that can import pcbnew')
A = A.parse_args(); ONLY = A.only.split(','); A.work = tempfile.mkdtemp()+'/work'

# ---------------------------------------------------------------- numbers from Tube.scad
TUBE_OD, BORE, TUBE_L = 32, 27.2, 500
HOLE_Z = 89                                  # panel cable hole
FOOT, END, CI = 8, 2.4, 74
HL = FOOT + CI + 2*END                       # top of the cell clip
CELL_D, CELL_L, CELL_Z = 21.2, 70.2, FOOT + END + 1
BZ, BY = HL + 10, -3                         # board bottom edge z, board back y
PAD = 14                                     # pads under the pipe in the bottom cap
PLATE, PL, TILT = 2, 170, math.radians(60)   # local frame in which the panel is drawn

# ---------------------------------------------------------------- board export
def sh(c, **k): return subprocess.run(c, check=True, capture_output=True, text=True, **k)
def prep():
    w = A.work; shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    for n in ('Models', 'MeshTubo.pretty'): shutil.copytree(f'{ROOT}/board/{n}', f'{w}/{n}')
    for n in ('MeshTubo.kicad_pro', 'MeshTubo.kicad_pcb', 'fp-lib-table'): shutil.copy(f'{ROOT}/board/{n}', w)
    code = '''import pcbnew,json,sys
b=pcbnew.LoadBoard('MeshTubo.kicad_pcb'); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard('MeshTubo.kicad_pcb',b); m=1e6
e=[(d.GetStart().x/m,d.GetStart().y/m) for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
xs=[p[0] for p in e]; ys=[p[1] for p in e]
j=dict(x0=min(xs),y0=min(ys),w=max(xs)-min(xs),l=max(ys)-min(ys),fp={f.GetReference():dict(x=f.GetX()/m,y=f.GetY()/m,pads=[(p.GetNumber(),p.GetX()/m,p.GetY()/m) for p in f.Pads()]) for f in b.GetFootprints()})
json.dump(j,open('board.json','w'))'''
    sh([A.kicad_python, '-c', code], cwd=w)
    j = json.load(open(f'{w}/board.json'))
    sh(['kicad-cli', 'pcb', 'export', 'glb', '--include-tracks', '--include-pads', '--include-zones', '--include-silkscreen',
        '--include-soldermask', '--subst-models', '--user-origin', f"{j['x0']}x{j['y0']}mm", '-f', '-o', 'b.glb', 'MeshTubo.kicad_pcb'], cwd=w)
    return j

bpy.ops.wm.read_factory_settings(use_empty=True)
J = prep()
BL, BW = J['l'], J['w']
def asm(kx, ky, h=0):                        # KiCad x,y (mm) and height above board back -> assembly
    return Vector((kx - J['x0'] - BW/2, BY + h, ky - J['y0'] + BZ))
BOARD_M = Matrix(((1,0,0,-BW/2), (0,0,1,BY), (0,-1,0,BZ), (0,0,0,1)))   # glb mm -> assembly

# ---------------------------------------------------------------- materials
MATS = {}
def mat(name, col, rough=.5, metal=0, bevel=0, **kw):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; MATS[name] = m
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*col, 1)
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    if bevel:
        n = m.node_tree.nodes.new('ShaderNodeBevel'); n.samples = 3; n.inputs['Radius'].default_value = bevel
        m.node_tree.links.new(n.outputs['Normal'], b.inputs['Normal'])
    return m
def noise_bump(m, scale, strength, dist=.05, stretch=None):
    t = m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3
    c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping')
    if stretch: mp.inputs['Scale'].default_value = stretch
    t.links.new(c.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs[0])
    b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], t.nodes['Principled BSDF'].inputs['Normal']); return m

chip   = mat('Chip epoxy', (.012,.012,.014), .45, bevel=.06)
tin    = mat('Tin', (.72,.72,.70), .28, 1, bevel=.04)
gold   = mat('ENIG gold', (.86,.58,.22), .25, 1)
goldpin= mat('Gold pin', (.86,.60,.24), .22, 1, bevel=.05)
copper = mat('Copper under mask', (.55,.85,.30), .4, .5)
mask   = mat('Solder mask', (.004,.10,.032), .32, Alpha=.82)
fr4    = mat('FR4 edge', (.27,.25,.12), .6)
silk   = mat('Silkscreen', (.82,.82,.80), .6)
cer    = mat('Ceramic capacitor', (.40,.24,.12), .45, bevel=.08)
cerw   = mat('Ceramic white', (.75,.73,.66), .5, bevel=.05)
jst    = mat('Nylon natural', (.83,.80,.70), .42, bevel=.08, Subsurface_Weight=.08, Subsurface_Radius=(.4,.35,.25))
blackp = mat('Black plastic', (.015,.015,.016), .5, bevel=.08)
modpcb = mat('Module PCB', (.004,.045,.075), .28, Coat_Weight=.3)
shield = noise_bump(mat('Shield can', (.56,.56,.56), .33, 1), 1.2, .05)
laser  = mat('Laser marking', (.10,.10,.10), .7, .3)
dot    = mat('Pin 1 mark', (.35,.35,.35), .7)
pvc    = mat('White PVC', (.80,.80,.77), .38, Subsurface_Weight=.05, Subsurface_Radius=(2,2,2))
pvccut = mat('PVC cut face', (.66,.66,.63), .7)
petg   = noise_bump(mat('PETG black', (.013,.013,.014), .40), .02, .35, .12, (.02,.02,60))
petgo  = noise_bump(mat('PETG black 2', (.013,.013,.014), .40), .02, .30, .10, (.02,.02,60))
wrap   = mat('Cell wrap', (.055,.34,.30), .32, Coat_Weight=.5, Coat_Roughness=.1)
steel  = mat('Nickel plated steel', (.66,.65,.62), .30, 1)
nickel = mat('Nickel strip', (.72,.69,.62), .34, 1)
paper  = mat('Insulator ring', (.78,.78,.74), .8)
red    = mat('Wire red', (.62,.015,.012), .4)
blk    = mat('Wire black', (.014,.014,.016), .4)
yel    = mat('Wire yellow', (.75,.50,.03), .4)
jacket = mat('Cable jacket', (.02,.02,.022), .5)
coax   = mat('Coax grey', (.14,.14,.15), .45)
kapton = mat('Kapton tape', (.75,.33,.03), .22, Alpha=.72, Coat_Weight=.5)
cuwire = mat('Copper wire', (.80,.36,.17), .30, 1)
foam   = noise_bump(mat('Foam', (.10,.10,.11), .95), 3, .8, .4)
cord   = mat('Nylon cord', (.75,.75,.70), .7)
stain  = noise_bump(mat('Stainless', (.62,.63,.64), .30, 1), .5, .06)
galv   = noise_bump(mat('Galvanised post', (.48,.50,.52), .46, .85), .06, .15, 1)
frame  = mat('Panel laminate', (.012,.014,.03), .16, Coat_Weight=1, Coat_Roughness=.03)
cellm  = mat('Solar cell', (.010,.022,.085), .24, .35, Coat_Weight=1, Coat_Roughness=.03)
finger = mat('Busbar', (.60,.62,.65), .35, .8, Coat_Weight=1, Coat_Roughness=.03)
backs  = mat('Panel back', (.72,.72,.70), .6)

# ---------------------------------------------------------------- helpers
LIB = {}                                     # name -> object (kept in the Parts scene collection until placed)
def obj(name, me, *ms):
    for m in ms:
        if m.name not in me.materials: me.materials.append(m)
    o = bpy.data.objects.new(name, me); return o
def smooth(me, ang=35):
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(ang)); return me
def from_bm(bm, name, *ms, ang=35):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); smooth(me, ang); return obj(name, me, *ms)
def box(name, x0, y0, z0, x1, y1, z1, m, bev=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((x0+(v.co.x+.5)*(x1-x0), y0+(v.co.y+.5)*(y1-y0), z0+(v.co.z+.5)*(z1-z0)))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=3, affect='EDGES', profile=.5)
    return from_bm(bm, name, m)
def lathe(name, prof, m, seg=96, a0=0, a1=360, axis=(0,0), close=False, cap=None):
    """revolve (r,z) profile around z; closed profile + partial angle gives a cut body with cap faces"""
    bm = bmesh.new(); full = abs(a1-a0-360) < 1e-6; n = seg if full else seg+1
    rings = [[bm.verts.new((axis[0]+r*math.cos(t), axis[1]+r*math.sin(t), z)) for r, z in prof]
             for t in (math.radians(a0+(a1-a0)*i/seg) for i in range(n))]
    k = len(prof)
    for i in range(seg):
        a, b = rings[i], rings[(i+1) % n]
        for p in range(k if close else k-1):
            q = (p+1) % k; f = [a[p], b[p], b[q], a[q]]
            try: bm.faces.new(f)
            except ValueError: pass
    capf = []
    if not full and close: capf = [bm.faces.new(rings[0]), bm.faces.new(rings[-1])]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    o = from_bm(bm, name, m)
    if cap:
        o.data.materials.append(cap)
        for p in o.data.polygons:
            if len(p.vertices) == k and not full and abs(p.normal.z) < .01 and k > 2 and p.area > 100: p.material_index = 1; p.use_smooth = False
    return o
def cyl(name, r, z0, z1, m, x=0, y=0, bev=0, seg=64):
    p = [(0,z0),(r-bev,z0),(r,z0+bev),(r,z1-bev),(r-bev,z1),(0,z1)] if bev else [(0,z0),(r,z0),(r,z1),(0,z1)]
    return lathe(name, p, m, seg, axis=(x,y))
def catmull(P, n=12):
    P = [Vector(p) for p in P]; Q = [2*P[0]-P[1]] + P + [2*P[-1]-P[-2]]; out = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        ta, tb, tc = (b-a).length**.5, (c-b).length**.5, (d-c).length**.5     # centripetal, no overshoot
        for s in range(n):
            t = ta + tb*s/n; t1, t2, t3 = ta, ta+tb, ta+tb+tc
            A1 = a*((t1-t)/t1)+b*(t/t1); A2 = b*((t2-t)/(t2-t1))+c*((t-t1)/(t2-t1)); A3 = c*((t3-t)/(t3-t2))+d*((t-t2)/(t3-t2))
            B1 = A1*((t2-t)/t2)+A2*(t/t2); B2 = A2*((t3-t)/(t3-t1))+A3*((t-t1)/(t3-t1)); out.append(B1*((t2-t)/(t2-t1))+B2*((t-t1)/(t2-t1)))
    return out + [P[-1]]
def wire(name, P, r, m, n=12, raw=False, seg=16):
    pts = [Vector(p) for p in P] if raw else catmull(P, n)
    bm = bmesh.new(); rings = []; u = None
    for i, p in enumerate(pts):
        t = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized()
        if u is None: u = t.orthogonal().normalized()
        u = (u - t*u.dot(t)).normalized(); w = t.cross(u)
        rings.append([bm.verts.new(p + r*(math.cos(a)*u + math.sin(a)*w)) for a in (2*math.pi*k/seg for k in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new([a[k], a[(k+1)%seg], b[(k+1)%seg], b[k]])
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    o = from_bm(bm, name, m); o['path'] = [c for p in pts for c in p]; o['r'] = r; return o
def strip(name, loop, z0, h, t, m):          # flat band following a 2D loop
    bm = bmesh.new(); n = len(loop); V = [Vector(p) for p in loop]; R = []
    for i, p in enumerate(V):
        d = (V[(i+1)%n]-V[i-1]).normalized(); o = Vector((d.y, -d.x))*t
        R.append([bm.verts.new((*q, z)) for q, z in ((p,z0),(p+o,z0),(p+o,z0+h),(p,z0+h))])
    for i in range(n):
        a, b = R[i], R[(i+1)%n]
        for k in range(4): bm.faces.new([a[k], a[(k+1)%4], b[(k+1)%4], b[k]])
    return from_bm(bm, name, m)
def stl(name, f, m, M=Matrix()):
    bpy.ops.object.select_all(action='DESELECT'); bpy.ops.wm.stl_import(filepath=f if f.endswith('.stl') else f'{ROOT}/enclosure/print/{f}.stl')
    o = bpy.context.selected_objects[0]; me = o.data; bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.transform(M); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.name = name; return obj(name, smooth(me), m)
def boolean(o, cutter, op='DIFFERENCE', name=None):
    s = bpy.context.scene; tmp = o.copy(); tmp.data = o.data.copy()
    for q in (tmp, cutter): s.collection.objects.link(q)
    md = tmp.modifiers.new('b', 'BOOLEAN'); md.object = cutter; md.operation = op; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); me.name = name or o.name
    for q in (tmp, cutter): bpy.data.objects.remove(q)
    return obj(name or o.name, smooth(me))
def join(name, os):
    ms, bm = [], bmesh.new()
    for o in os:
        k = len(bm.faces); nv = len(bm.verts); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        for v in bm.verts[nv:]: v.co = o.matrix_basis @ v.co
        for f in bm.faces[k:]:
            m = o.data.materials[f.material_index]
            if m not in ms: ms.append(m)
            f.material_index = ms.index(m)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in ms: me.materials.append(m)
    return smooth(me) and obj(name, me)

# ---------------------------------------------------------------- board
def load_board():
    bpy.ops.import_scene.gltf(filepath=f'{A.work}/b.glb')
    col = bpy.data.collections.new('Board'); known = set(J['fp']); groups = {}
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH': continue
        q, ref = o, None
        while q:
            if q.name.split('.')[0] in known: ref = q.name.split('.')[0]; break
            q = q.parent
        groups.setdefault(ref or o.data.name.split('.')[0].split('_')[-1], []).append(o)
    R = {}
    for ref, os in groups.items():
        info = []
        for o in os:
            M = Matrix.Scale(1000, 4) @ o.matrix_world; P = [M @ v.co for v in o.data.vertices]
            lo = Vector(map(min, zip(*P))); hi = Vector(map(max, zip(*P))); info.append((o, M, lo, hi))
        for i, (o, M, lo, hi) in enumerate(info):
            me = o.data.copy(); me.transform(M); src = [(tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) if m else None) for m in me.materials] or [None]
            new = [pick(ref, c, lo, hi, info) for c in src]; idx = [p.material_index for p in me.polygons]
            me.materials.clear()
            for m in new: me.materials.append(m)
            me.polygons.foreach_set('material_index', [min(k, len(new)-1) for k in idx])
            n = bpy.data.objects.new(ref if ref in known else f'PCB {ref}', me); n['ref'] = ref; col.objects.link(n); R.setdefault(ref, []).append(n)
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
    return col, R
def pick(ref, c, lo, hi, info):
    d = hi - lo; lum = sum(c)/3 if c else None; k = ref.rstrip('0123456789')
    if ref == 'copper' or ref == 'via': return copper
    if ref == 'pad': return gold
    if ref == 'silkscreen': return silk
    if ref == 'soldermask': return mask
    if ref == 'PCB': return fr4
    if k == 'C': return tin if abs(c[0]-c[2]) < .1 else cer
    if k == 'F': return tin if abs(c[0]-c[2]) < .1 else cerw
    if k in ('R', 'RN'): return chip if lum < .1 else tin
    if k == 'D': return chip if d.x*d.y*d.z == max((h-l).x*(h-l).y*(h-l).z for _,_,l,h in info) else tin
    if k == 'U': return chip if lum < .1 else (dot if lo.z > 2.2 and d.z < .05 else tin)
    if ref == 'J3': return blackp if lum < .1 else goldpin
    if k == 'J': return jst if c[0] > .7 else tin
    if k == 'A':
        if c[0] > .8 and c[2] < .1: return gold
        if lum < .05 and c[1] > .03: return modpcb
        if lum < .05: return laser if d.z < .05 else blackp
        if d.x > 6 and d.y > 6: return shield
        return goldpin if c[0] > .8 else tin
    return tin
BOARD, REFS = load_board()

# ---------------------------------------------------------------- scenes
def scene(name, w, h, exposure=0, look='AgX - Medium High Contrast'):
    s = bpy.data.scenes.new(name); s.unit_settings.system = 'METRIC'; s.unit_settings.scale_length = .001; s.unit_settings.length_unit = 'MILLIMETERS'
    r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = max(1, round(100*A.scale))
    r.threads_mode = 'FIXED'; r.threads = A.threads; r.use_persistent_data = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
    c = s.cycles; c.device = 'CPU'; c.samples = A.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 5; c.caustics_reflective = c.caustics_refractive = False
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except TypeError: pass
    s.view_settings.exposure = exposure; return s
def look(o, target, up=None):
    d = Vector(target) - o.location
    if up is None: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y'); return
    z = -d.normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
def camera(s, loc, target, lens, up=None, fstop=None, focus=None, ortho=None):
    c = bpy.data.cameras.new(s.name+' camera'); o = bpy.data.objects.new(c.name, c); s.collection.objects.link(o); s.camera = o
    c.lens = lens; c.clip_start = 1; c.clip_end = 20000; o.location = loc; look(o, target, up)
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus or target)-Vector(loc)).length
    return o
def area(s, loc, target, size, power, col=(1,1,1), sy=None, cam=False):
    l = bpy.data.lights.new('Softbox', 'AREA'); l.size = size; l.energy = power; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('Softbox', l); o.location = loc; look(o, target); o.visible_camera = cam; s.collection.objects.link(o); return o
def world(s, stops, strength=1, cam=None):
    """vertical gradient; stops = [(0..1 from nadir to zenith, colour)]"""
    w = bpy.data.worlds.new(s.name); s.world = w; w.use_nodes = True; t = w.node_tree; L = t.links.new
    def grad(stops):
        c = t.nodes.new('ShaderNodeTexCoord'); sep = t.nodes.new('ShaderNodeSeparateXYZ'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1
        r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'
        while len(r.color_ramp.elements) < len(stops): r.color_ramp.elements.new(.5)
        for e, (p, col) in zip(r.color_ramp.elements, stops): e.position = p; e.color = (*col, 1)
        L(c.outputs['Generated'], sep.inputs[0]); L(sep.outputs['Z'], mr.inputs[0]); L(mr.outputs[0], r.inputs[0]); return r.outputs[0]
    b = t.nodes['Background']; L(grad(stops), b.inputs[0]); b.inputs[1].default_value = strength
    if cam:
        b2 = t.nodes.new('ShaderNodeBackground'); L(grad(cam), b2.inputs[0]); lp = t.nodes.new('ShaderNodeLightPath'); mx = t.nodes.new('ShaderNodeMixShader')
        L(lp.outputs['Is Camera Ray'], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes['World Output'].inputs[0])
def put(s, o, M=Matrix()):
    c = bpy.data.objects.new(o.name, o.data); c.matrix_world = M; s.collection.objects.link(c); return c
def board(s, M=Matrix()):
    e = bpy.data.objects.new('Board', None); e.instance_type = 'COLLECTION'; e.instance_collection = BOARD; e.matrix_world = M; s.collection.objects.link(e); return e
def floor(s, z, col, M=Matrix(), rough=.6):
    m = mat(f'Backdrop {s.name}', col, rough); bm = bmesh.new()
    P = [(-3000,-2000,z),(3000,-2000,z)] ; bm.faces.new([bm.verts.new(p) for p in ((-3000,-3000,z),(3000,-3000,z),(3000,3000,z),(-3000,3000,z))]); o = from_bm(bm, 'Backdrop', m); return put(s, o, M)
def render(s, f):
    s.render.filepath = f; bpy.context.window.scene = s if bpy.context.window else None; bpy.ops.render.render(write_still=True, scene=s.name); print('WROTE', f, flush=True)
P = {}                                        # parts by name
def bbox(ref):
    v = [q.co for o in REFS[ref] for q in o.data.vertices]; return Vector(map(min, zip(*v))), Vector(map(max, zip(*v)))
def ax(bx, by, bz): return BOARD_M @ Vector((bx, by, bz))

# ---- printed parts and pipe
P['cap_bottom'] = stl('Cap bottom', 'cap-bottom', petg, Matrix.Translation((0,0,-2.4-PAD)))
P['cap_top'] = stl('Cap top', 'cap-top-plain', petg, Matrix.Translation((0,0,TUBE_L+3)) @ Matrix.Rotation(math.pi, 4, 'X'))
ri, ro = BORE/2, TUBE_OD/2
prof = [(ri,.4),(ri+.4,0),(ro-.4,0),(ro,.4),(ro,TUBE_L-.4),(ro-.4,TUBE_L),(ri+.4,TUBE_L),(ri,TUBE_L-.4)]
P['pipe_cut'] = lathe('Pipe, front cut away', prof, pvc, 96, 180, 360, close=True, cap=pvccut)
drill = cyl('drill', 3.5, 0, 30, pvccut); drill.data.transform(Matrix.Translation((0,0,HOLE_Z)) @ Matrix.Rotation(-math.pi/2, 4, 'X'))
P['pipe'] = boolean(lathe('Pipe', prof, pvc, 128, close=True), drill, name='Pipe')
def cutbox(): return box('cut', -60, 0, -60, 60, 60, 600, petg)
P['cap_bottom_cut'] = boolean(P['cap_bottom'], cutbox(), name='Cap bottom, cut'); P['cap_top_cut'] = boolean(P['cap_top'], cutbox(), name='Cap top, cut')
# ---- 21700 cell with welded tabs
z0, z1, r = CELL_Z, CELL_Z+CELL_L, CELL_D/2
P['cell'] = join('Cell 21700', [
    lathe('w', [(8.4,z0+.05),(r-.9,z0),(r-.25,z0+.25),(r,z0+.9),(r,z1-6.2),(r-.35,z1-5.5),(r-.35,z1-4.9),(r,z1-4.2),(r,z1-1.0),(r-.3,z1-.4),(r-1,z1-.15),(8.2,z1-.2)], wrap, 128, axis=(0,0)),
    lathe('b', [(0,z0+.1),(8.5,z0+.1)], steel, axis=(0,0)), lathe('i', [(4.6,z1-.5),(8.3,z1-.3)], paper, axis=(0,0)),
    lathe('t', [(0,z1),(3.9,z1),(4.4,z1-.3),(4.7,z1-.9)], steel, axis=(0,0))])
P['tabs'] = join('Nickel tabs', [box('tp', -3.5, -3.2, z1, 3.5, 7.6, z1+.15, nickel), box('tn', -3.5, -5, z0-.15, 3.5, 7.6, z0, nickel)]
    + [cyl('spot', .45, a, b, steel, x=x, y=y, seg=12) for a, b in ((z1+.1, z1+.19), (z0-.19, z0-.1)) for x in (-1.6, 1.6) for y in (-1.8, .6)])
P['tape'] = join('Tab insulation', [box('k', -5, -4, z1+.25, 5, 8.3, z1+.31, kapton), box('k', -5, -6, z0-.31, 5, 8.3, z0-.25, kapton)])

# ---- cell leads to the PH plug in J2
def plug(name, ref, w, t, stick, m=jst):
    lo, hi = bbox(ref); c = (lo+hi)/2; h = (1.6+hi.z)/2; a = ax(c.x, stick, h)     # stick = length showing below the board edge
    b = box(name, a.x-w/2, a.y-t/2, a.z, a.x+w/2, a.y+t/2, a.z+stick+5.5, m, .25)
    ribs = [box('rib', a.x+s*w*.22-.35, a.y+t/2-.05, a.z+.3, a.x+s*w*.22+.35, a.y+t/2+.35, a.z+stick+.5, m) for s in (-1, 1)]
    return join(name, [b]+ribs), a
P['ph'], ph = plug('PHR-2 plug', 'J2', 4.7, 3.5, 2.5)
P['xh'], xh = plug('XHP-2 plug', 'J1', 5.7, 4.2, 3.0)
pad = lambda ref, n: next((x, y) for k, x, y in J['fp'][ref]['pads'] if k == n)
xp, xn = asm(*pad('J2', '1')).x, asm(*pad('J2', '2')).x
# ---- panel cable from J1 through the pipe wall
p1, p2 = asm(*pad('J1', '1')).x, asm(*pad('J1', '2')).x; hz = HOLE_Z
P['cable_stub'] = wire('Panel cable, cut short', [(0,11.5,hz),(0,15.5,hz),(-1.5,20.5,hz),(-7,23.5,hz),(-14,24,hz),(-26,24,hz)], 2, jacket)

# ---- thermistor on the middle of the cell, soldered in TH1
zm = CELL_Z+CELL_L/2; t1, t2 = (asm(*pad('TH1', n), 1.6) for n in ('1', '2'))
a, b = sorted((t1, t2), key=lambda p: p.x)
bm = bmesh.new(); g = []
for i in range(61):
    t = math.radians(78+72*i/60); row = []
    for k in range(25):
        z = zm-6+12*k/24; x, y = 10.68*math.cos(t), 10.68*math.sin(t); h = 0
        d = math.hypot(x/1.3, (z-zm)/2.4); h = max(h, 1.35*math.exp(-d**4*.35))
        if z > zm: h = max(h, .85*math.exp(-(x/1.1)**4))
        row.append(bm.verts.new((x*(1+h/10.68), y*(1+h/10.68), z)))
    g.append(row)
for i in range(60):
    for k in range(24): bm.faces.new([g[i][k], g[i+1][k], g[i+1][k+1], g[i][k+1]])
P['ntc_tape'] = from_bm(bm, 'Thermistor tape', kapton, ang=80)

# ---- antenna and its socket
feed = TUBE_L-3-73                              # sleeve dipole: 73 mm wire up, 82 x 8 mm sleeve down
copper = mat('Copper sleeve', (.72,.33,.16), .32, 1)
ipx = [o for o in REFS['A2'] if 2 < o.dimensions.x < 3 and 2 < o.dimensions.y < 3 and max(v.co.z for v in o.data.vertices) > 3.6 and o.data.materials[0] is gold]
def ctr(o): v = [q.co for q in o.data.vertices]; lo, hi = Vector(map(min, zip(*v))), Vector(map(max, zip(*v))); return Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, hi.z))
antl = J['fp']['A2']['pads'][[p[0] for p in J['fp']['A2']['pads']].index('12')]
c = min((ctr(o) for o in ipx), key=lambda c: abs(c.x+J['x0']-antl[1])); I = ax(*c)
ipex = lathe('ipex', [(0,-.35),(1.35,-.35),(1.35,.55),(1.1,.75),(0,.75)], goldpin, 32); ipex.data.transform(Matrix.Translation(I) @ Matrix.Rotation(-math.pi/2, 4, 'X'))
cy = I.y+.25
# ---- panel
F = Matrix.Translation((0,18+PL*math.cos(TILT),20)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix(((1,0,0,0),(0,math.cos(TILT),-math.sin(TILT),0),(0,math.sin(TILT),math.cos(TILT),0),(0,0,0,1)))
q = [box('lam', -32.5, 2.5, PLATE+.05, 32.5, 167.5, PLATE+3, frame, .2), box('back', -32, 3, PLATE+.03, 32, 167, PLATE+.2, backs)]
for cx in (-14.9, 14.9):
    for k in range(6):
        y0 = 6+26.6*k; q.append(box('cell', cx-14.4, y0, PLATE+2.9, cx+14.4, y0+26, PLATE+3.02, cellm))
        q += [box('bus', cx+d-.45, y0, PLATE+2.9, cx+d+.45, y0+26, PLATE+3.035, finger) for d in (-7.2, 7.2)]
        q += [box('fin', cx-14, y0+1+i*2, PLATE+2.9, cx+14, y0+1.09+i*2, PLATE+3.03, finger) for i in range(13)]
P['panel'] = join('Solar panel 165x65', q); P['panel'].data.transform(F)
def hull(P):
    P = sorted(set(P)); H = []
    for S in (P, P[::-1]):
        h = []
        for p in S:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        H += h[:-1]
    return H
ang = [2*math.pi*i/160 for i in range(160)]
# ---------------------------------------------------------------- pictures
def studio(s, floor_z):
    world(s, [(0,(.25,.25,.26)),(.5,(.50,.51,.53)),(1,(.85,.88,.92))], .5)
    area(s, (-110,-140,120), (10,-50,0), 80, 260000, (1,.97,.93)); area(s, (130,0,110), (10,-50,0), 70, 110000, (.92,.96,1))
    floor(s, floor_z, (.55,.57,.59))
def scene_board():
    s = scene('Board top', 2400, 1500); board(s); studio(s, -2.2)
    camera(s, (150,-215,150), (11.5,-51,1), 92, fstop=16); return s
def scene_back():
    s = scene('Board back', 2400, 1500); M = Matrix.Translation((0,-BL,1.6)) @ Matrix.Rotation(math.pi, 4, 'X'); board(s, M); studio(s, -8.7)
    camera(s, (150,-215,150), (12,-52,-6), 86, fstop=16); return s


# ---------------------------------------------------------------- frame, wires and antenna
fb=noise_bump(mat('PETG black 3',(.013,.013,.014),.40),.02,.25,.1,(.02,.02,60)); blk2=mat('Shrink',(.012,.012,.014),.5)
# ---- frame. Fingers and rings are drawn pressed in by the 27.2 mm bore
def bend(o,rules):
    for v in o.data.vertices:
        for ang,z0,d in rules:
            c,s_=math.cos(ang),math.sin(ang); r=v.co.x*c+v.co.y*s_; t=-v.co.x*s_+v.co.y*c; u=(v.co.z-z0)*d
            if abs(t)<2.06 and r>10.8 and .5<u<24.5: k=.52*min(1,u/19.7); v.co.x-=k*c; v.co.y-=k*s_
    return o
def press(o,hub):
    R=max(math.hypot(v.co.x,v.co.y) for v in o.data.vertices)
    for v in o.data.vertices:
        r=math.hypot(v.co.x,v.co.y)
        if r>hub: k=(hub+(r-hub)*(13.5-hub)/(R-hub))/r; v.co.x*=k; v.co.y*=k
    return o
for n in('battery','tray','mast','ring','tipring'): sh(['openscad','-o',f'{A.work}/{n}.stl','-D',f'part="{n}"','-D','print=false',f'{ROOT}/enclosure/Frame.scad'])   # in place, not as printed
fr={n:stl('Frame '+n,f'{A.work}/{n}.stl',petgo if n in('battery','mast') else fb) for n in('battery','tray','mast','ring','tipring')}
P['battery_free']=obj('Battery free',fr['battery'].data.copy()); P['tray_free']=obj('Tray free',fr['tray'].data.copy())
P['f_battery']=bend(fr['battery'],[(0,31,1),(math.pi,31,1)]); P['f_tray']=bend(fr['tray'],[(math.radians(12),174,-1),(math.radians(168),174,-1)])
P['f_mast']=fr['mast']; P['f_ring']=press(fr['ring'],5.6); P['f_tip']=press(fr['tipring'],3.1)
# ---- pipe with the snap holes
def hole(): c=cyl('d',3,-30,30,pvccut); c.data.transform(Matrix.Translation((0,0,13))@Matrix.Rotation(math.pi/2,4,'Y')); return c
P['pipe']=boolean(P['pipe'],hole(),name='Pipe'); P['pipe_cut']=boolean(P['pipe_cut'],hole(),name='Pipe cut')
P['cap_loose']=stl('Cap bottom, loose','cap-bottom',petgo,Matrix.Translation((0,0,-16.4)))
# ---- cell in the middle of the clip, wires in front of it
def on(x,z,r=11.45): return (x,math.sqrt(r*r-x*x),z)
P['red']=wire('Cell + lead',[(1.2,2.3,z1+.95),(3,3.2,z1+1.2),(5.8,4.1,z1+2.4),(xp,4.0,z1+5.5),(xp,3.0,ph.z-3.0),(xp,1.6,ph.z-1.2),(xp,ph.y,ph.z+.8)],.7,red)
P['black']=wire('Cell - lead',[(2.4,2.5,z0-.95),(3.4,6,z0-1.0),(5.2,9.6,z0-.9),on(6.6,z0+3),on(7,z0+10),on(7,40),on(7,60),on(7,z1-3),(6.9,8.4,z1+3),(6.4,6.2,z1+7),(xn,3.6,ph.z-2.4),(xn,1.4,ph.z-.9),(xn,ph.y,ph.z+.8)],.7,blk)
def pv(n,p,x1,x2,zb,xo,m): return wire(n,[(p,xh.y,xh.z+.8),(p,xh.y+.5,xh.z-1.2),(p,6,xh.z-5),on(x1,82),on(x1,70),on(x1,zb+6),on((x1+x2)/2,zb),on(x2,zb+6),on(x2,66),on(x2,80),(xo,11.5,87.4),(xo,12.8,hz),(xo,15,hz)],.62,m,seg=12)
P['panel_leads']=join('Panel leads',[pv('PV+',p1,-3.9,-.9,46,.7,red),pv('PV-',p2,-5.6,.8,42,-.7,blk)] if p1>p2 else [pv('PV+',p1,-5.6,.8,42,-.7,red),pv('PV-',p2,-3.9,-.9,46,.7,blk)])
def lead2(t,dx): return [t+Vector((0,-1.2,0)),t+Vector((0,1.6,0)),t+Vector((0,3.6,-1.6)),Vector((2.4+dx,4.4,BZ+4)),Vector((3+dx,7,90)),Vector((3.7+dx,10.6,82)),on(3.9+dx,72,11.2),on(3.9+dx*.8,56,11.2),on(3.9+dx*.6,zm+1,11.2)]
bead=lathe('Bead',[(0,-1.9),(.7,-1.5),(1.05,-.4),(1.0,.5),(.5,1.5),(0,1.8)],blk,24); bead.data.transform(Matrix.Translation((3.9,10.9,zm)))
P['ntc']=join('Thermistor',[wire('n1',lead2(a,-.4),.32,yel),wire('n2',lead2(b,.4),.32,yel),bead])
P['ntc_tape'].data.transform(Matrix.Rotation(math.radians(-20),4,'Z'))
P['cord']=wire('Pull cord',[(1.4,-8.0,3.2),(.4,-7.4,3.4),(.4,-9.6,3.5),(.4,-11.4,3.0),(1.2,-11.6,-1),(3.6,-6,-6),(5,3,-9),(0,7,-9.4),(-5,3,-9),(-3.4,-6,-6),(-.6,-11.2,-1.4),(0,-11.3,2.2)],.6,cord)
# ---- antenna: 73 mm wire, tube, heat shrink, and 300 mm of coax with its spare folded in front of the radio
cop=mat('Copper sleeve',(.72,.33,.16),.32,1)
P['antenna']=join('Sleeve dipole',[cyl('w',1,feed+3.5,feed+73,cuwire),lathe('s',[(3.5,feed-82),(4,feed-82),(4,feed),(3.5,feed)],cop,64,close=True),cyl('hs',1.6,feed+1.2,feed+11,blk2),cyl('ins',.42,feed,feed+3,cerw),lathe('rim',[(3.4,feed-.3),(4.1,feed-.4),(4.35,feed+.1),(3.9,feed+.7),(3.2,feed+.4),(.9,feed+.25),(.9,feed-.1)],tin,64,close=True)])
jk=mat('Coax brown',(.30,.14,.05),.38); cx=I.x
P['coax']=join('Coax',[ipex,box('crimp',cx-.75,cy-.5,I.z-3.2,cx+.75,cy+.6,I.z-1.0,goldpin,.15),
    wire('x',[(cx,cy,I.z-2.6),(cx,cy+.6,I.z-5),(cx,cy+1.6,I.z-10),(cx+.2,5.2,172),(cx+2.6,5.6,163.5),(1.2,5.6,160.5),(5,5.6,164),(6.6,5.6,172),(6.6,5.4,186),(5.4,5.2,197),(2,3.6,206),(.2,1.0,212.5),(0,0,220),(0,0,260),(0,0,feed-60),(0,0,feed)],.9,jk)])
P['tie']=join('Cable tie',[boolean(box('t',-5.9,-9.4,347.6,5.9,4.95,350,blackp,.3),box('u',-5.1,-8.6,340,5.1,4.1,360,blackp)),box('hd',-2.2,4.7,346.9,1.8,7.2,350.7,blackp,.3)])
FR=['f_battery','f_tray','f_mast','f_ring','f_tip']; GUTS=['cell','tabs','tape','ph','xh','red','black','panel_leads','ntc','ntc_tape','cord','antenna','coax','tie']
SKY=[(0,(.35,.35,.36)),(.5,(.62,.63,.65)),(1,(.9,.92,.95))]
def bench(n,w,h,c,D,dist,lens,items,bg=(.40,.43,.46),z=None,up=(0,0,1)):
    s=scene(n,w,h,.75); world(s,SKY,.8,cam=[(0,bg),(1,bg)])
    for i in items: put(s,*i)
    c=Vector(c); D=Vector(D).normalized(); R=D.cross(Vector((0,0,1))).normalized(); k=dist*18/lens/60
    area(s,c+D*130*k-R*90*k+Vector((0,0,130*k)),c,70*k,210000*k*k,(1,.97,.93)); area(s,c+D*110*k+R*130*k+Vector((0,0,20*k)),c,70*k,75000*k*k,(.92,.96,1)); area(s,c-D*110*k+Vector((0,0,120*k)),c,60*k,90000*k*k)
    camera(s,c+D*dist,c,lens,up=up); return s
T=Matrix.Translation
_b=boolean
def boolean(o,c,op='DIFFERENCE',name=None):
    q=_b(o,c,op,name); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q.data); bm.free()
    if q.data.has_custom_normals: q.data.normals_split_custom_set_from_vertices([(0,0,0)]*len(q.data.vertices))
    for f in q.data.polygons: f.use_smooth=False
    return q
pipe_end=boolean(P['pipe'],box('c',-60,-60,44,60,60,600,pvccut),name='Pipe end')
lowtray=boolean(P['tray_free'],box('c',-60,-60,113,60,60,300,fb),name='Tray low'); hibat=boolean(P['battery_free'],box('c',-60,-60,-20,60,60,76,petgo),name='Clip top')

# ---------------------------------------------------------------- panel holder, ties and standoffs
nyl=mat('Black nylon',(.012,.012,.013),.38); Z=50
PZ=38; T15=Matrix.Translation((0,21+165*math.sin(math.radians(15)),PZ+3))@Matrix.Rotation(math.radians(15),4,'X')
M2=T15@Matrix(((-1,0,0,0),(0,0,1,.35-PLATE),(0,1,0,-2.4),(0,0,0,1)))@F.inverted()
P['panel'].data.transform(M2); P['panel_out']=obj('Solar panel, half in',P['panel'].data.copy()); P['panel_out'].data.transform(T15@Matrix.Translation((0,0,60))@T15.inverted())
circ=lambda r,y=0:[(round(r*math.cos(t),4),round(y+r*math.sin(t),4)) for t in ang]
def tie(n,loop,z,h,t,hx,hy,rot):
    b=strip('b',loop,z,h,t,nyl); w=h*1.25
    q=box('h',-h*.75,-.2,z+h/2-w/2,h*.75,h*.62+1,z+h/2+w/2,nyl,.4); tl=box('t',h*.5,.7,z+h*.05,h*2.1,.7+t*.8,z+h*.95,nyl,.2); q=join('q',[q,tl])
    q.data.transform(Matrix.Translation((hx,hy,0))@Matrix.Rotation(rot,4,'Z')); return join(n,[b,q])
q=stl('Panel holder','panel-holder-165x65',petg); q.data.transform(Matrix.Translation((0,0,PZ))); parts=[q]
for z in(PZ+8.2,PZ+162.4-34.3): parts.append(tie('Holder tie',hull(circ(16.05)+[(sx*14.6,y) for sx in(-1,1) for y in(20.5,21.7)]),z,7.6,1.3,6,-17.6,math.pi))
parts.append(wire('Panel wires',[(0,14,89),(0,24,89.5),(3,34,93),(8,44,104),(10,46,112)],1.5,jacket))

def outdoors(name,mast):
    q=list(parts); R=20
    if mast:
        py=-53-R/math.sin(math.radians(60)); top=1500; so=stl('Standoff','standoff',petg)
        for z in(20,197):
            o=obj('Standoff',so.data.copy()); o.data.transform(T((0,0,z))); q.append(o)
            q.append(tie('Pipe tie',hull(circ(16.05)+[(sx*13.05,y) for sx in(-1,1) for y in(-22,-10)]),z+6.6,7.6,1.5,16.05,0,-math.pi/2))
            q.append(tie('Mast tie',hull(circ(R+.05,py)+[(sx*16.6,-45.4) for sx in(-1,1)]),z+8.2,7.6,1.5,R+.05,py,-math.pi/2))
    else:
        py=-18-R; top=240
        for z in(26,204,216): q.append(tie('Post tie',hull(circ(16.05)+circ(R+.05,py)),z,7.6,1.5,18.6,-14.5,-math.pi/2-math.radians(6)))
    s=scene(name,1500,2200,.25)
    world(s,[(0,(.10,.12,.07)),(.40,(.20,.24,.13)),(.485,(.42,.47,.36)),(.52,(.80,.84,.85)),(.62,(.55,.70,.86)),(1,(.22,.42,.75))],.9,cam=[(0,(.16,.20,.10)),(.425,(.24,.30,.15)),(.475,(.45,.52,.40)),(.515,(.80,.85,.84)),(.60,(.50,.67,.84)),(1,(.25,.45,.75))])
    for n in('pipe','cap_bottom','cap_top','panel'): put(s,P[n])
    for o in q: put(s,o)
    put(s,lathe('Post',[(R-2.4,-900),(R,-900),(R,top-.4),(R-.4,top),(R-2,top),(R-2.4,top-.4)],galv,128,axis=(0,py),close=True))
    l=bpy.data.lights.new('Sun','SUN'); l.energy=3.2; l.angle=math.radians(2); l.color=(1,.93,.84); o=bpy.data.objects.new('Sun',l); o.location=(420,430,600); look(o,(0,0,100)); s.collection.objects.link(o)
    camera(s,(1290,1200,330),(0,-10,241),111); return s
def holder_back():
    s=scene('Panel holder',1500,1500,.25); world(s,[(0,(.30,.32,.34)),(.5,(.62,.65,.68)),(1,(.95,.97,1))],1.,cam=[(0,(.50,.53,.56)),(1,(.60,.63,.66))])
    put(s,P['panel_out']); put(s,parts[0])
    l=bpy.data.lights.new('Sun','SUN'); l.energy=3.; l.angle=math.radians(6); o=bpy.data.objects.new('Sun',l); o.location=(-420,-330,600); look(o,(0,30,100)); s.collection.objects.link(o)
    camera(s,(-560,-620,420),(0,38,152),128); return s
def inside(name,h,cz,width):                 # the pipe lies along the picture, seen from the panel side
    s=scene(name,2400,h,.4); world(s,SKY,.6)
    for q in ['pipe_cut','cap_bottom_cut','cap_top_cut']+FR+GUTS+['cable_stub']: put(s,P[q])
    board(s,BOARD_M); k=width/240
    area(s,(130*k,150*k,cz-90*k),(0,0,cz),110*k,230000*k*k,(1,.97,.93)); area(s,(-90*k,170*k,cz+100*k),(0,0,cz),110*k,90000*k*k,(.92,.96,1))
    floor(s,0,(.20,.25,.29),T((0,-24,0))@Matrix.Rotation(-math.pi/2,4,'X'))
    d=900; e=math.radians(20); camera(s,(d*math.sin(e),d*math.cos(e),cz),(0,0,cz),36*d/width,up=(1,0,0)); return s
def frame_apart():                           # the frame together, and below it pulled apart
    s=scene('Frame',2400,430,.6); world(s,SKY,.9); W=580; cz=248; k=W/240
    straight=join('Coax, straight',[cyl('x',.9,203,feed-80,jk)])
    for x,d in ((22,0),(-22,28)):
        for o,z in [(P['f_battery'],-d),(P['cell'],-d),(P['f_tray'],0)]+[(o,d) for o in (P['f_mast'],P['f_ring'],P['f_tip'],P['antenna'],straight)]: put(s,o,T((x,0,z)))
        board(s,T((x,0,0))@BOARD_M)
    area(s,(130*k,150*k,cz-90*k),(0,0,cz),130*k,230000*k*k,(1,.97,.93)); area(s,(-90*k,170*k,cz+100*k),(0,0,cz),130*k,120000*k*k,(.92,.96,1))
    floor(s,0,(.80,.82,.84),T((0,-24,0))@Matrix.Rotation(-math.pi/2,4,'X'))
    d=1100; e=math.radians(24); camera(s,(d*math.sin(e),d*math.cos(e),cz),(-6,0,cz),36*d/W,up=(1,0,0)); return s
def cap_shut():
    c=lambda o,m,n: boolean(o,box('c',-60,0,-60,60,60,80,m),name=n)
    return bench('Cap shut',1100,1100,(0,0,10),(.22,1,.16),420,235,[(c(pipe_end,pvccut,'Pipe end, cut'),),(c(P['cap_loose'],petgo,'Cap, cut'),)])
def buckle_shut():
    c=lambda o,m,n: boolean(o,box('c',-60,-60,60,60,-8.0,140,m),name=n)
    return bench('Buckle shut',1100,1100,(0,-8,94.5),(.2,-1,.12),420,290,[(c(hibat,petgo,'Clip, cut'),),(c(lowtray,fb,'Tray, cut'),)])
MAKE={'board':scene_board,'board-back':scene_back,'inside':lambda:inside('Inside',330,243.5,545),'inside-electronics':lambda:inside('Inside, electronics',640,101,238),
 'frame':frame_apart,
 'post':lambda:outdoors('On a short post',False),'mast':lambda:outdoors('On a tall mast',True),'panel-holder':holder_back,
 'cap-open':lambda:bench('Cap open',1100,1100,(0,0,0),(1,.62,.42),420,152,[(pipe_end,),(P['cap_loose'],T((0,0,-30)))]),'cap-shut':cap_shut,
 'buckle-open':lambda:bench('Buckle open',1100,1100,(0,-6,93),(.75,-1,.30),420,200,[(hibat,T((0,0,-9))),(lowtray,T((0,0,9)))]),'buckle-shut':buckle_shut}
SCENES={n:MAKE[n]() for n in NAMES if n in ONLY or 'scene' in ONLY}
for n,s in SCENES.items():
    if n in ONLY: render(s,f'{A.out}/{n}.jpg')
if 'scene' in ONLY:
    bpy.data.scenes.remove(bpy.data.scenes['Scene'])
    for n,s in SCENES.items(): s.render.filepath=f'//{n}.jpg'; s.render.resolution_percentage=100
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out+'/scene.blend'),compress=True)
shutil.rmtree(os.path.dirname(A.work))
