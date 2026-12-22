"""Builds every in-game model from code and renders it to isometric sprites.

Run with Blender's Python module (pip install bpy pillow):
    python tools/blender/render_sprites.py assets/sprites all
    python tools/blender/render_sprites.py assets/sprites spearman town tree
or inside Blender:
    blender -b -P tools/blender/render_sprites.py -- assets/sprites all

The camera is orthographic at 30 degrees elevation, so one map tile (1 Blender unit square)
renders as a 128x64 px diamond (2x the game's 64x32 logical tile).
Game +x is Blender +X, game +y is Blender -Y. Models face +X.
Parts painted pure magenta are recoloured to the player's colour by the game.
"""
import bpy, sys, os, math, json
from mathutils import Vector
from PIL import Image
import numpy as np

PPU = 90.5097  # pixels per Blender unit
RIGHT = Vector((0.7071, 0.7071, 0))
UP = Vector((-0.35355, 0.35355, 0.86603))
VIEW = Vector((-0.61237, 0.61237, -0.5))
R = math.radians

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = os.path.abspath(args[0])
WHAT = args[1:] or ['all']
TMP = os.path.join(OUT, '_tmp%d.png' % os.getpid())
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- scene basics
def srgb(hexstr):
    h = hexstr.lstrip('#')
    out = []
    for n in (0, 2, 4):
        c = int(h[n:n + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1)


MATS = {}


def mat(hexstr, rough=0.85, noise=0.0, scale=14.0, metal=0.0, bump=0.0, grain=None, brick=None):
    key = (hexstr, rough, noise, scale, metal, bump, grain, brick)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(hexstr)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        outn = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(bsdf.outputs[0], outn.inputs[0])
    col = srgb(hexstr)
    bsdf.inputs['Base Color'].default_value = col
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if brick:
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        bt = nt.nodes.new('ShaderNodeTexBrick')
        bt.inputs['Color1'].default_value = col
        bt.inputs['Color2'].default_value = srgb(brick)
        bt.inputs['Mortar'].default_value = srgb('#5a4030')
        bt.inputs['Scale'].default_value = scale
        bt.inputs['Mortar Size'].default_value = 0.025
        nt.links.new(geo.outputs['Position'], bt.inputs['Vector'])
        nt.links.new(bt.outputs['Color'], bsdf.inputs['Base Color'])
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.5
        nt.links.new(bt.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs[0], bsdf.inputs['Normal'])
        MATS[key] = m
        return m
    if noise > 0 or bump > 0:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        if grain:
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            mp = nt.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = grain
            nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
            nt.links.new(mp.outputs[0], tex.inputs['Vector'])
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = 4
        if noise > 0:
            rng = nt.nodes.new('ShaderNodeMapRange')
            rng.inputs['To Min'].default_value = 1 - noise
            rng.inputs['To Max'].default_value = 1 + noise * 0.6
            nt.links.new(tex.outputs[0], rng.inputs[0])
            mul = nt.nodes.new('ShaderNodeVectorMath')
            mul.operation = 'SCALE'
            mul.inputs[0].default_value = col[:3]
            nt.links.new(rng.outputs[0], mul.inputs['Scale'])
            nt.links.new(mul.outputs[0], bsdf.inputs['Base Color'])
        if bump > 0:
            b = nt.nodes.new('ShaderNodeBump')
            b.inputs['Strength'].default_value = bump
            nt.links.new(tex.outputs[0], b.inputs['Height'])
            nt.links.new(b.outputs[0], bsdf.inputs['Normal'])
    MATS[key] = m
    return m


def reset(w, h, ax, ay):
    """Empty scene with camera, light and shadow catcher. (ax, ay) is where the model origin lands."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = 48
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 3
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.render.image_settings.compression = 10
    s.render.use_persistent_data = True
    s.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new('w')
    s.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg:
        bg.inputs[0].default_value = (1, 1, 1, 1)
        bg.inputs[1].default_value = 0.6
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = 3.6
    sun.angle = R(8)
    so = bpy.data.objects.new('sun', sun)
    s.collection.objects.link(so)
    so.rotation_euler = (-Vector((-0.4, -0.75, 1.7))).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.lights.new('fill', 'SUN')
    fill.energy = 0.9
    fill.color = (0.75, 0.85, 1.0)
    fo = bpy.data.objects.new('fill', fill)
    s.collection.objects.link(fo)
    fo.rotation_euler = (-Vector((1.0, -0.2, 0.5))).to_track_quat('-Z', 'Y').to_euler()
    fo.visible_shadow = False
    fill.use_shadow = False
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = max(w, h) / PPU
    cam.clip_end = 200
    co = bpy.data.objects.new('cam', cam)
    s.collection.objects.link(co)
    s.camera = co
    target = UP * ((ay - h / 2) / PPU) - RIGHT * ((ax - w / 2) / PPU)
    co.location = target - VIEW * 60
    co.rotation_euler = (R(60), 0, R(45))
    bpy.ops.mesh.primitive_plane_add(size=60)
    bpy.context.active_object.is_shadow_catcher = True
    return s


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    a = np.array(Image.open(path))
    al = a[..., 3].astype(np.float32)
    al = np.where(al < 200, np.clip((al - 20) * 1.1, 0, 255), al)  # drop faint shadow-catcher noise
    a[..., 3] = al.astype(np.uint8)
    a[a[..., 3] == 0] = 0
    Image.fromarray(a).save(path)


# ---------------------------------------------------------------- mesh helpers
def fin(o, loc, mt, parent, rot=(0, 0, 0), scale=None, smooth=False):
    o.location = loc
    o.rotation_euler = [R(a) for a in rot]
    if scale:
        o.scale = scale
    if parent:
        o.parent = parent
    if mt:
        o.data.materials.append(mt)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = smooth == 'all' or len(p.vertices) == 4
    return o


def empty(loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new('e', None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = [R(a) for a in rot]
    if parent:
        o.parent = parent
    return o


def box(sx, sy, sz, loc, mt, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    return fin(bpy.context.active_object, loc, mt, parent, rot, (sx, sy, sz))


def cyl(r, h, loc, mt, parent=None, rot=(0, 0, 0), r2=None, verts=12, scale=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    return fin(bpy.context.active_object, loc, mt, parent, rot, scale, smooth=verts > 6)


def sph(r, loc, mt, parent=None, scale=None, rot=(0, 0, 0), seg=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), radius=r)
    return fin(bpy.context.active_object, loc, mt, parent, rot, scale, smooth='all')


def ico(r, loc, mt, parent=None, scale=None, rot=(0, 0, 0), sub=2, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r)
    return fin(bpy.context.active_object, loc, mt, parent, rot, scale, smooth='all' if smooth else False)


def torus(R1, r, loc, mt, parent=None, rot=(0, 0, 0), scale=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=r, major_segments=24, minor_segments=8)
    return fin(bpy.context.active_object, loc, mt, parent, rot, scale, smooth='all')


def prism(w, d, h, loc, mt, parent=None, rot=(0, 0, 0)):
    """Gable roof: ridge along X, width w, span d, height h, base at local z=0."""
    v = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, 0, h), (w / 2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 5, 2), (0, 3, 2, 1)]
    me = bpy.data.meshes.new('prism')
    me.from_pydata(v, [], f)
    me.update()
    o = bpy.data.objects.new('prism', me)
    bpy.context.scene.collection.objects.link(o)
    return fin(o, loc, mt, parent, rot)


# ---------------------------------------------------------------- palette
TEAM = '#ff00ff'
C = dict(skin='#a8714a', cloth='#e6dcc6', thatch='#b3944f', thatch2='#94783f', timber='#6b4a2e', dark='#3f2b1c',
         mud='#b38a62', brick='#a55b3d', stone='#8f8b83', white='#d9cfb8', iron='#565b61', brass='#b58f36',
         hay='#c7ad5c', hide='#7a5738', earth='#8a7250', leaf1='#3d6a2b', leaf2='#547f38', leaf3='#2e5323',
         terracotta='#a85f3a', elephant='#75706c', ivory='#e9e2cf')


def TH():
    return mat(C['thatch'], 0.95, noise=0.5, scale=1.0, bump=1.0, grain=(70, 70, 5))


def TIM():
    return mat(C['timber'], 0.8, noise=0.4, scale=1.0, bump=0.6, grain=(45, 45, 4))


def BR():
    return mat(C['brick'], 0.9, scale=7.0, brick='#8c4a30')


def team(rough=0.8):
    return mat(TEAM, rough)


def flag(loc, parent=None, h=1.2, rot=0):
    g = empty(loc, parent, (0, 0, rot))
    cyl(0.025, h, (0, 0, h / 2), mat(C['dark']), g, verts=8)
    box(0.36, 0.02, 0.24, (0.2, 0, h - 0.14), team(), g)
    sph(0.04, (0, 0, h + 0.02), mat(C['brass'], 0.4, metal=0.8), g, seg=8)
    return g


def palisade(x0, y0, x1, y1, h=0.5, r=0.045, mt=None, step=0.115):
    mt = mt or mat(C['timber'], noise=0.25)
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    for i in range(n + 1):
        t = i / n
        hh = h * (0.92 + 0.16 * ((i * 7919) % 10) / 10)
        cyl(r, hh, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, hh / 2), mt, verts=7)
        cyl(r, r * 2, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, hh + r), mt, r2=0.005, verts=7)


def yard(n, colour=None):
    box(n - 0.12, n - 0.12, 0.04, (0, 0, 0.02), mat(colour or C['earth'], noise=0.22, scale=9))


# ---------------------------------------------------------------- people and animals
def human(parent, torso='skin', dhoti='cloth', head='turban', headcol=None, sash=False, scale=1.0, loc=(0, 0, 0), beard=False):
    """Jointed figure. Returns joints: root, body, hipL/R, kneeL/R, shL/R, elL/R, handL/R (items attach to hands)."""
    skin = mat(C['skin'], 0.6, noise=0.05, scale=30)
    gold = mat(C['brass'], 0.35, metal=0.9)
    hair = mat('#1b1512', 0.7)
    j = {}
    j['root'] = root = empty(loc, parent)
    root.scale = (scale, scale, scale)
    j['body'] = body = empty((0, 0, 0.52), root)
    bare = torso == 'skin'
    tm = skin if bare else (team() if torso == 'team' else mat(torso, noise=0.25, scale=60, bump=0.4))
    sph(0.11, (0, 0, 0.02), tm if not bare else skin, body, scale=(0.85, 1.15, 0.8))
    cyl(0.1, 0.17, (0, 0, 0.12), tm, body, r2=0.118, scale=(0.8, 1.1, 1))
    sph(0.15, (0.005, 0, 0.27), tm, body, scale=(0.74, 1.12, 0.95))
    if bare:
        for y in (0.06, -0.06):
            sph(0.06, (0.07, y, 0.3), skin, body, scale=(0.6, 1, 0.8), seg=10)
        torus(0.078, 0.011, (0.012, 0, 0.375), gold, body, rot=(0, 18, 0), scale=(0.9, 1.1, 1))
    else:
        for z in (0.12, 0.2, 0.28):
            torus(0.118, 0.008, (0, 0, z), mat('#8f7f55'), body, scale=(0.8, 1.12, 1))
    if sash:
        cyl(0.125, 0.34, (0, 0, 0.19), team(), body, rot=(40, 0, 0), scale=(0.9, 0.3, 1.25))
    cyl(0.042, 0.07, (0, 0, 0.4), skin, body, verts=8)
    # head
    sph(0.105, (0.005, 0, 0.5), skin, body, scale=(1, 0.92, 1.1))
    sph(0.022, (0.105, 0, 0.49), skin, body, seg=6)
    for y in (0.04, -0.04):
        sph(0.015, (0.092, y, 0.515), hair, body, seg=6)
        sph(0.022, (0, y * 2.5, 0.495), skin, body, seg=6)
        sph(0.014, (0, y * 2.6, 0.468), gold, body, seg=6)
    box(0.02, 0.09, 0.016, (0.098, 0, 0.462), hair, body)
    if beard:
        sph(0.07, (0.05, 0, 0.44), hair, body, scale=(0.9, 1.05, 0.9), seg=8)
    sph(0.103, (-0.018, 0, 0.515), hair, body, scale=(1, 0.95, 1.05))
    hc = team() if headcol is None else mat(headcol, noise=0.1, scale=50)
    if head == 'turban':
        sph(0.128, (-0.005, 0, 0.585), hc, body, scale=(1.05, 1.05, 0.62))
        torus(0.1, 0.03, (0, 0, 0.565), hc, body, rot=(12, 0, 0))
        torus(0.085, 0.03, (0, 0, 0.6), hc, body, rot=(-14, 8, 0))
        sph(0.05, (0.02, 0.04, 0.655), hc, body, seg=8)
        sph(0.018, (0.11, 0, 0.59), gold, body, seg=6)
    elif head == 'band':
        torus(0.1, 0.02, (0, 0, 0.545), hc, body)
        sph(0.05, (-0.085, 0, 0.6), hair, body, seg=8)
    # dhoti with a front pleat and a coloured waistband
    dm = team() if dhoti == 'team' else mat(C[dhoti] if dhoti in C else dhoti, noise=0.18, scale=1.0, bump=0.5, grain=(60, 60, 3))
    cyl(0.175, 0.31, (0, 0, -0.13), dm, body, r2=0.125, scale=(0.84, 1.08, 1), verts=16)
    box(0.03, 0.1, 0.3, (0.135, 0, -0.14), dm, body, rot=(0, -6, 0))
    torus(0.125, 0.026, (0, 0, 0.015), team() if dhoti != 'team' else gold, body, scale=(0.86, 1.1, 1))
    box(0.03, 0.06, 0.16, (0.11, 0.07, -0.07), team() if dhoti != 'team' else gold, body)
    for side, y in (('L', 0.065), ('R', -0.065)):
        hip = j['hip' + side] = empty((0, y, 0), body)
        cyl(0.058, 0.26, (0, 0, -0.13), skin, hip, r2=0.07, verts=10)
        knee = j['knee' + side] = empty((0, 0, -0.26), hip)
        sph(0.056, (0, 0, 0), skin, knee, seg=8)
        cyl(0.04, 0.25, (0, 0, -0.125), skin, knee, r2=0.054, verts=10)
        box(0.15, 0.08, 0.045, (0.035, 0, -0.245), skin, knee)
        torus(0.043, 0.01, (0, 0, -0.21), gold, knee)
    for side, y in (('L', 0.185), ('R', -0.185)):
        sh = j['sh' + side] = empty((0, y, 0.33), body)
        sph(0.058, (0, 0, 0), tm if not bare else skin, sh, seg=10)
        cyl(0.04, 0.17, (0, 0, -0.085), skin, sh, r2=0.048, verts=10)
        torus(0.047, 0.012, (0, 0, -0.09), gold, sh)
        el = j['el' + side] = empty((0, 0, -0.17), sh)
        sph(0.04, (0, 0, 0), skin, el, seg=8)
        cyl(0.032, 0.17, (0, 0, -0.085), skin, el, r2=0.04, verts=10)
        torus(0.034, 0.009, (0, 0, -0.14), gold, el)
        sph(0.04, (0, 0, -0.18), skin, el, seg=8)
        j['hand' + side] = empty((0, 0, -0.18), el)
    return j


def pose_human(j, aR=0, aL=0, wR=0, wL=0, legL=0, legR=0, lean=0, bob=0, xR=0, xL=0, eR=18, eL=18, kL=0, kR=0):
    j['shR'].rotation_euler = (R(-xR), R(aR), 0)
    j['shL'].rotation_euler = (R(xL), R(aL), 0)
    j['elR'].rotation_euler = (0, R(-eR), 0)
    j['elL'].rotation_euler = (0, R(-eL), 0)
    j['handR'].rotation_euler = (0, R(wR + eR), 0)
    j['handL'].rotation_euler = (0, R(wL + eL), 0)
    j['hipL'].rotation_euler = (0, R(legL), 0)
    j['hipR'].rotation_euler = (0, R(legR), 0)
    j['kneeL'].rotation_euler = (0, R(kL), 0)
    j['kneeR'].rotation_euler = (0, R(kR), 0)
    j['body'].rotation_euler = (0, R(lean), 0)
    j['body'].location.z = 0.52 + bob


def spear(hand, length=1.15, grip=0.42):
    cyl(0.013, length, (0, 0, length / 2 - grip), mat(C['thatch2']), hand, verts=6)
    cyl(0.03, 0.14, (0, 0, length - grip + 0.07), mat(C['iron'], 0.35, metal=0.9), hand, r2=0.002, verts=6)


def sword(hand):
    cyl(0.018, 0.1, (0, 0, 0), mat(C['dark']), hand, verts=6)
    box(0.02, 0.13, 0.03, (0, 0, 0.06), mat(C['brass'], 0.4, metal=0.8), hand)
    box(0.012, 0.075, 0.46, (0, 0, 0.3), mat('#b9bec4', 0.3, metal=0.9), hand)


def axe(hand):
    cyl(0.015, 0.42, (0, 0, 0.13), mat(C['timber']), hand, verts=6)
    box(0.1, 0.02, 0.09, (0.045, 0, 0.3), mat(C['iron'], 0.35, metal=0.9), hand)


def bow(hand):
    wood = mat('#8a6a35')
    cyl(0.014, 0.5, (-0.05, 0, 0.245), wood, hand, rot=(0, -11.5, 0), verts=6)
    cyl(0.014, 0.5, (-0.05, 0, -0.245), wood, hand, rot=(0, 11.5, 0), verts=6)
    cyl(0.005, 0.97, (-0.1, 0, 0), mat('#e8e2d0'), hand, verts=4)


def shield(sh, tall=False):
    if tall:
        cyl(0.16, 0.03, (0.02, 0.07, -0.08), mat(C['hide'], noise=0.35, scale=25, bump=0.4), sh, rot=(90, 0, 0), scale=(1, 1, 1.5), verts=16)
        torus(0.155, 0.012, (0.02, 0.085, -0.08), mat(C['brass'], 0.4, metal=0.8), sh, rot=(90, 0, 0), scale=(1, 1.5, 1))
        cyl(0.05, 0.035, (0.02, 0.078, -0.08), team(), sh, rot=(90, 0, 0), scale=(1, 1, 2.6))
    else:
        cyl(0.18, 0.03, (0.02, 0.07, -0.08), team(), sh, rot=(90, 0, 0), verts=18)
        torus(0.175, 0.014, (0.02, 0.085, -0.08), mat(C['brass'], 0.4, metal=0.8), sh, rot=(90, 0, 0))
        sph(0.055, (0.02, 0.09, -0.08), mat(C['brass'], 0.4, metal=0.8), sh, scale=(1, 0.5, 1), seg=8)


def quiver(body):
    cyl(0.035, 0.3, (-0.1, -0.03, 0.2), mat(C['hide']), body, rot=(0, -18, 0), verts=8)
    for dy in (-0.012, 0.012):
        cyl(0.006, 0.12, (-0.165, -0.03 + dy, 0.39), mat(C['cloth']), body, rot=(0, -18, 0), verts=4)


def horse(parent, coat='#6e4a30', loc=(0, 0, 0), scale=1.0, cloth=True):
    m = mat(coat, 0.75, noise=0.08, scale=12)
    dk = mat('#2a1e17')
    j = {}
    j['root'] = root = empty(loc, parent)
    root.scale = (scale,) * 3
    j['body'] = body = empty((0, 0, 0.6), root)
    sph(0.2, (0, 0, 0), m, body, scale=(2.05, 0.82, 0.95))
    j['neck'] = neck = empty((0.3, 0, 0.08), body, (0, 38, 0))
    cyl(0.11, 0.38, (0, 0, 0.17), m, neck, r2=0.075, scale=(1.15, 0.75, 1))
    sph(0.085, (0.06, 0, 0.38), m, neck, scale=(1.85, 0.8, 0.85), rot=(0, 52, 0))
    box(0.03, 0.02, 0.3, (-0.085, 0, 0.2), dk, neck)
    for y in (-0.045, 0.045):
        cyl(0.02, 0.06, (-0.01, y, 0.47), m, neck, r2=0.003, verts=5)
    j['tail'] = tail = empty((-0.39, 0, 0.06), body, (0, -25, 0))
    cyl(0.03, 0.36, (0, 0, -0.18), dk, tail, r2=0.012, verts=6)
    if cloth:
        cyl(0.2, 0.26, (-0.02, 0, 0.02), team(), body, rot=(90, 0, 0), scale=(1, 0.97, 1.3), verts=16)
    for name, x, y in (('FL', 0.27, 0.085), ('FR', 0.27, -0.085), ('BL', -0.29, 0.085), ('BR', -0.29, -0.085)):
        leg = j[name] = empty((x, y, -0.08), body)
        cyl(0.045, 0.5, (0, 0, -0.25), m, leg, r2=0.03, verts=8)
        cyl(0.036, 0.05, (0, 0, -0.5), dk, leg, verts=8)
    return j


def pose_horse(j, ph=None, pitch=0, bob=0):
    if ph is None:
        a = b = c = d = 0
    else:
        a, b = 34 * math.sin(ph), 34 * math.sin(ph + 0.9)
        c, d = 34 * math.sin(ph + math.pi), 34 * math.sin(ph + math.pi + 0.9)
    for n, v in (('FL', a), ('FR', b), ('BL', c), ('BR', d)):
        j[n].rotation_euler = (0, R(v), 0)
    j['body'].rotation_euler = (0, R(pitch), 0)
    j['body'].location.z = 0.6 + bob


def elephant(parent, loc=(0, 0, 0), scale=1.0, cloth=True):
    m = mat(C['elephant'], 0.9, noise=0.14, scale=9, bump=0.25)
    j = {}
    j['root'] = root = empty(loc, parent)
    root.scale = (scale,) * 3
    j['body'] = body = empty((0, 0, 0.95), root)
    sph(0.4, (-0.05, 0, 0), m, body, scale=(1.5, 0.9, 1.0), seg=18)
    if cloth:
        sph(0.4, (-0.08, 0, 0.05), team(), body, scale=(1.02, 0.93, 0.98), seg=18)
        sph(0.4, (-0.08, 0, 0.065), mat(C['brass'], 0.5, metal=0.6), body, scale=(1.08, 0.9, 0.96), seg=18)
        sph(0.4, (-0.08, 0, 0.08), team(), body, scale=(0.94, 0.88, 0.95), seg=18)
    j['head'] = head = empty((0.5, 0, 0.12), body)
    sph(0.26, (0.12, 0, 0), m, head, scale=(1.0, 0.9, 1.08), seg=16)
    sph(0.12, (0.1, 0, 0.21), m, head, scale=(1, 1.5, 0.8), seg=10)
    for s in (1, -1):
        sph(0.24, (0.02, s * 0.25, 0.0), m, head, scale=(0.22, 0.75, 1.0), rot=(0, 0, s * 28), seg=12)
        cyl(0.035, 0.36, (0.36, s * 0.11, -0.22), mat(C['ivory'], 0.4), head, rot=(0, 118, s * 8), r2=0.006, verts=8)
    segs = j['trunk'] = []
    prev = empty((0.3, 0, -0.05), head, (0, 150, 0))
    r = 0.085
    for n in range(6):
        cyl(r * 0.84, 0.16, (0, 0, 0.08), m, prev, r2=r, verts=9)
        segs.append(prev)
        prev = empty((0, 0, 0.15), prev)
        r *= 0.84
    j['tail'] = tail = empty((-0.64, 0, 0.1), body, (0, -15, 0))
    cyl(0.025, 0.45, (0, 0, -0.22), m, tail, r2=0.012, verts=6)
    for name, x, y in (('FL', 0.3, 0.19), ('FR', 0.3, -0.19), ('BL', -0.38, 0.19), ('BR', -0.38, -0.19)):
        leg = j[name] = empty((x, y, -0.2), body)
        cyl(0.115, 0.75, (0, 0, -0.375), m, leg, r2=0.12, verts=10)
    return j


def pose_elephant(j, ph=None, lift=0, pitch=0):
    v = 16 * math.sin(ph) if ph is not None else 0
    for n, s in (('FL', 1), ('BR', 1), ('FR', -1), ('BL', -1)):
        j[n].rotation_euler = (0, R(v * s), 0)
    j['body'].rotation_euler = (0, R(pitch), 0)
    j['head'].rotation_euler = (0, R(-lift * 0.35), 0)
    sway = 5 * math.sin(ph * 1) if ph is not None else 0
    for n, sgm in enumerate(j['trunk']):
        base = 150 if n == 0 else 0
        curl = (8 if n else 0) - lift * (0.9 if n else 0.5) + (sway if n == 2 else 0)
        sgm.rotation_euler = (0, R(base + curl), 0)


# ---------------------------------------------------------------- unit definitions
N_WALK, N_ATK, N_DIE = 6, 5, 4
FRAMES = [('idle', 0)] + [('walk', i) for i in range(N_WALK)] + [('attack', i) for i in range(N_ATK)] + [('die', i) for i in range(N_DIE)]
DIRS = [1, 2, 3, 4, 5]
FALL = [22, 52, 80, 88]


def swing_attack(i):  # sword / axe
    return [dict(aR=-40, wR=60, lean=0, eR=40), dict(aR=-130, wR=95, lean=-7, eR=75), dict(aR=-140, wR=110, lean=-8, eR=80),
            dict(aR=-75, wR=150, lean=10, eR=25), dict(aR=-48, wR=162, lean=14, eR=8)][i]


def thrust_attack(i):  # spear
    return [dict(aR=-30, wR=95, lean=0, eR=60), dict(aR=10, wR=85, lean=-6, eR=95), dict(aR=-40, wR=130, lean=4, eR=60),
            dict(aR=-95, wR=186, lean=16, eR=6), dict(aR=-75, wR=165, lean=8, eR=25)][i]


def bow_attack(i):
    return [dict(aL=-60, wL=65, aR=-60, eL=10, eR=40), dict(aL=-90, wL=90, aR=-85, eL=4, eR=30), dict(aL=-90, wL=90, aR=-72, lean=-4, eL=4, eR=85),
            dict(aL=-90, wL=90, aR=-66, lean=-5, eL=4, eR=115), dict(aL=-88, wL=90, aR=-80, lean=-2, eL=4, eR=50)][i]


def walk_legs(i, amp=30):
    ph = 2 * math.pi * i / N_WALK
    return dict(legL=amp * math.sin(ph), legR=-amp * math.sin(ph), bob=0.018 * abs(math.cos(ph)),
                kL=50 * max(0, -math.cos(ph)), kR=50 * max(0, math.cos(ph))), ph


def make_foot(kind):
    """Returns (set_pose(anim, i), fall_axis)."""
    root = empty()
    opts = dict(
        villager=dict(torso='skin', dhoti='cloth', head='band', sash=True),
        spearman=dict(torso='skin', dhoti='team', head='turban', headcol=C['cloth'], sash=True),
        swordsman=dict(torso='#c9b98f', dhoti='cloth', head='turban', beard=True),
        archer=dict(torso='skin', dhoti='#7d8a4a', head='turban', sash=True),
    )[kind]
    j = human(root, **opts)
    idle = dict(aR=-12, wR=45, aL=6, wL=0)
    if kind == 'villager':
        axe(j['handR']); atk = swing_attack
    elif kind == 'spearman':
        spear(j['handR']); shield(j['elL'], tall=True); atk = thrust_attack
        idle = dict(aR=-14, wR=18, aL=-30)
    elif kind == 'swordsman':
        sword(j['handR']); shield(j['elL']); atk = swing_attack
        idle = dict(aR=-15, wR=70, aL=-32)
    else:
        bow(j['handL']); quiver(j['body']); atk = bow_attack
        idle = dict(aR=4, aL=-28, wL=32)
    fixedL = kind in ('spearman', 'swordsman', 'archer')

    def set_pose(anim, i):
        p = dict(idle)
        root.rotation_euler = (0, 0, 0); root.location = (0, 0, 0)
        if anim == 'walk':
            legs, ph = walk_legs(i)
            p.update(legs)
            p['aR'] = p.get('aR', 0) + 9 * math.sin(ph)
            if not fixedL:
                p['aL'] = 6 - 22 * math.sin(ph)
        elif anim == 'attack':
            p.update(atk(i))
            p['legL'], p['legR'], p['kL'], p['kR'] = -22, 16, 22, 8
        elif anim == 'die':
            a = FALL[i]
            root.rotation_euler = (0, R(-a), 0)
            root.location = (0.25 * math.sin(R(a)), 0, 0.09 * math.sin(R(a)))
            p.update(aR=-30 - a * 0.6, aL=-20 - a * 0.5, legL=10, legR=-14, kL=30, kR=10)
        pose_human(j, **p)
    return root, set_pose


def make_horseman():
    root = empty()
    h = horse(root)
    j = human(h['body'], torso='#c9b98f', dhoti='cloth', head='turban', scale=0.95, loc=(-0.02, 0, -0.33))
    spear(j['handR'], length=1.0, grip=0.4)
    shield(j['elL'])

    def set_pose(anim, i):
        root.rotation_euler = (0, 0, 0); root.location = (0, 0, 0)
        p = dict(aR=-25, wR=40, aL=-40, legL=-38, legR=-38, xL=0, xR=0)
        ph, pitch, bob = None, 0, 0
        if anim == 'walk':
            ph = 2 * math.pi * i / N_WALK
            bob = 0.03 * abs(math.sin(ph)); pitch = 3 * math.sin(ph)
        elif anim == 'attack':
            p.update([dict(aR=-30, wR=110), dict(aR=-10, wR=112), dict(aR=-60, wR=160), dict(aR=-100, wR=205), dict(aR=-75, wR=175)][i])
            pitch = [0, -5, -7, 2, 0][i]
        elif anim == 'die':
            a = FALL[i]
            root.rotation_euler = (R(a), 0, 0)
            root.location = (0, 0, 0.2 * math.sin(R(a)))
        pose_human(j, kL=70, kR=70, **p)
        j['hipL'].rotation_euler = (R(-22), R(-38), 0)
        j['hipR'].rotation_euler = (R(22), R(-38), 0)
        pose_horse(h, ph, pitch, bob)
    return root, set_pose


def make_chariot():
    root = empty()
    car = empty((-0.55, 0, 0), root)
    wood = TIM()
    box(0.62, 0.5, 0.05, (0, 0, 0.3), wood, car)
    box(0.04, 0.5, 0.32, (0.3, 0, 0.47), team(), car)
    for s in (1, -1):
        box(0.62, 0.03, 0.26, (0, s * 0.25, 0.44), wood, car)
        box(0.62, 0.035, 0.05, (0, s * 0.25, 0.58), mat(C['brass'], 0.5, metal=0.6), car)
    cyl(0.025, 1.15, (0.85, 0, 0.36), wood, car, rot=(0, 86, 0), verts=6)
    cyl(0.02, 0.56, (1.42, 0, 0.42), wood, car, rot=(90, 0, 0), verts=6)
    wheels = []
    for s in (1, -1):
        w = empty((0, s * 0.3, 0.27), car)
        torus(0.24, 0.028, (0, 0, 0), mat(C['dark']), w, rot=(90, 0, 0))
        for a in (0, 45, 90, 135):
            box(0.46, 0.02, 0.03, (0, 0, 0), wood, w, rot=(0, a, 0))
        cyl(0.05, 0.07, (0, 0, 0), mat(C['brass'], 0.5, metal=0.6), w, rot=(90, 0, 0), verts=8)
        wheels.append(w)
    h1 = horse(root, coat='#6e4a30', loc=(0.6, 0.2, 0), scale=0.92)
    h2 = horse(root, coat='#b9a68c', loc=(0.6, -0.2, 0), scale=0.92)
    driver = human(car, torso='skin', dhoti='cloth', head='turban', headcol=C['cloth'], scale=0.9, loc=(0.14, 0.06, 0.32))
    arch = human(car, torso='skin', dhoti='team', head='turban', sash=True, scale=0.9, loc=(-0.14, -0.06, 0.32))
    bow(arch['handL']); quiver(arch['body'])

    def set_pose(anim, i):
        root.rotation_euler = (0, 0, 0); root.location = (0, 0, 0)
        ph, bob = None, 0
        ap = dict(aR=4, aL=-28, wL=32)
        if anim == 'walk':
            ph = 2 * math.pi * i / N_WALK
            bob = 0.025 * abs(math.sin(ph))
            for w in wheels:
                w.rotation_euler = (0, R(45 * i / N_WALK * 2), 0)
        elif anim == 'attack':
            ap = bow_attack(i)
        elif anim == 'die':
            a = FALL[i]
            root.rotation_euler = (R(a), 0, 0)
            root.location = (0, 0, 0.25 * math.sin(R(a)))
        pose_human(arch, **ap)
        pose_human(driver, aR=-45, aL=-45, eR=50, eL=50)
        pose_horse(h1, ph, 0, bob)
        pose_horse(h2, None if ph is None else ph + 1.3, 0, bob)
    return root, set_pose


def make_elephant():
    root = empty()
    e = elephant(root)
    mahout = human(e['body'], torso='skin', dhoti='cloth', head='turban', scale=0.78, loc=(0.3, 0, 0.0))
    rider = human(e['body'], torso='#c9b98f', dhoti='cloth', head='turban', scale=0.8, loc=(-0.22, 0, 0.02))
    spear(rider['handR'], length=1.0, grip=0.4)
    cyl(0.012, 0.3, (0, 0, 0.1), mat(C['iron'], 0.4, metal=0.8), mahout['handR'], verts=5)

    def set_pose(anim, i):
        root.rotation_euler = (0, 0, 0); root.location = (0, 0, 0)
        ph, lift, pitch = None, 0, 0
        rp = dict(aR=-20, wR=30, aL=-10)
        if anim == 'walk':
            ph = 2 * math.pi * i / N_WALK
        elif anim == 'attack':
            lift = [10, 55, 80, 20, -8][i]
            pitch = [0, -4, -6, 4, 2][i]
            rp = [dict(aR=-30, wR=110), dict(aR=-10, wR=112), dict(aR=-60, wR=160), dict(aR=-100, wR=205), dict(aR=-75, wR=175)][i]
        elif anim == 'die':
            a = FALL[i]
            root.rotation_euler = (R(a), 0, 0)
            root.location = (0, 0, 0.36 * math.sin(R(a)))
        for hj in (mahout, rider):
            pose_human(hj, kL=80, kR=80, **(rp if hj is rider else dict(aR=-35, wR=60, aL=-30)))
            hj['hipL'].rotation_euler = (R(-30), R(-55), 0)
            hj['hipR'].rotation_euler = (R(30), R(-55), 0)
        pose_elephant(e, ph, lift, pitch)
    return root, set_pose


UNITS = {
    'villager': (144, 72, 110, lambda: make_foot('villager')),
    'spearman': (144, 72, 110, lambda: make_foot('spearman')),
    'swordsman': (144, 72, 110, lambda: make_foot('swordsman')),
    'archer': (144, 72, 110, lambda: make_foot('archer')),
    'horseman': (192, 96, 140, make_horseman),
    'chariot': (240, 120, 160, make_chariot),
    'elephant': (240, 120, 172, make_elephant),
}


def render_unit(name):
    size, ax, ay, builder = UNITS[name]
    reset(size, size, ax, ay)
    root, set_pose = builder()
    spin = empty()
    root.parent = spin
    sheet = Image.new('RGBA', (size * len(FRAMES), size * len(DIRS)))
    for row, d in enumerate(DIRS):
        spin.rotation_euler = (0, 0, R(-45 * d))
        for col, (anim, i) in enumerate(FRAMES):
            set_pose(anim, i)
            render(TMP)
            sheet.paste(Image.open(TMP), (col * size, row * size))
    sheet.save(os.path.join(OUT, name + '.png'), optimize=True)
    return dict(file=name + '.png', fw=size, fh=size, ax=ax, ay=ay, dirs=DIRS,
                anims=dict(idle=[0, 1], walk=[1, N_WALK], attack=[1 + N_WALK, N_ATK], die=[1 + N_WALK + N_ATK, N_DIE]))


# ---------------------------------------------------------------- buildings
def b_town():
    yard(4)
    th = TH()
    wh = mat(C['white'], noise=0.1, scale=20)
    br = BR()
    tim = TIM()
    box(3.0, 2.2, 0.22, (-0.35, 0.45, 0.13), br)
    box(0.5, 0.9, 0.08, (1.3, 0.05, 0.08), br); box(0.3, 0.9, 0.16, (1.2, 0.05, 0.1), br)
    box(2.5, 1.5, 0.75, (-0.4, 0.6, 0.6), wh)
    cyl(0.86, 2.75, (-0.4, 0.6, 0.97), th, rot=(0, 90, 0), scale=(0.78, 1, 1), verts=28)
    for x in (0.985, -1.785):
        torus(0.74, 0.07, (x, 0.6, 0.97), tim, rot=(0, 90, 0), scale=(1, 1, 0.78))
    cyl(0.4, 0.03, (0.99, 0.6, 1.05), mat(C['dark']), rot=(0, 90, 0), scale=(0.8, 1, 1), verts=16)
    for n in range(6):
        x = -1.5 + n * 0.44
        cyl(0.055, 0.8, (x, -0.28, 0.62), tim, verts=8)
        box(0.16, 0.16, 0.05, (x, -0.28, 1.03), tim)
    box(2.7, 0.35, 0.05, (-0.4, -0.2, 1.07), tim)
    box(2.7, 0.5, 0.04, (-0.4, -0.32, 1.12), th, rot=(-14, 0, 0))
    for x in (-1.2, -0.4, 0.4):
        cyl(0.05, 0.22, (x, 0.6, 1.75), mat(C['brass'], 0.4, metal=0.8), r2=0.005, verts=8)
        sph(0.06, (x, 0.6, 1.66), mat(C['brass'], 0.4, metal=0.8), seg=8)
    box(0.02, 0.4, 0.5, (0.86, 0.6, 0.5), team())
    box(0.5, 0.02, 0.42, (-0.4, -0.16, 0.5), team())
    # side shrine-like store with gable roof
    box(0.9, 0.8, 0.5, (1.25, 1.3, 0.3), mat(C['mud'], noise=0.15))
    prism(1.1, 1.05, 0.45, (1.25, 1.3, 0.55), th)
    # gateway (torana) at the front corner
    for px, py in ((1.82, -1.0), (1.0, -1.82)):
        cyl(0.07, 1.35, (px, py, 0.7), tim, verts=10)
        sph(0.09, (px, py, 1.4), mat(C['brass'], 0.4, metal=0.8), seg=8)
    for z, ln in ((0.95, 1.5), (1.12, 1.6), (1.29, 1.7)):
        box(ln, 0.08, 0.07, (1.41, -1.41, z), tim, rot=(0, 0, 45))
    flag((1.75, -0.45, 0), h=1.5, rot=-45)
    flag((0.45, -1.75, 0), h=1.5, rot=-45)
    palisade(-1.88, -1.88, -1.88, 1.88, 0.42)
    palisade(-1.88, 1.88, 1.88, 1.88, 0.42)
    palisade(1.88, 1.88, 1.88, -0.5, 0.42)
    palisade(-1.88, -1.88, 0.4, -1.88, 0.42)
    for px, py in ((0.6, -0.9), (0.78, -0.75), (-1.4, -1.2)):
        sph(0.11, (px, py, 0.13), mat(C['terracotta'], 0.6), scale=(1, 1, 1.15), seg=10)


def b_house():
    yard(2)
    th = TH()
    box(1.15, 1.0, 0.5, (-0.12, 0.12, 0.29), mat(C['mud'], noise=0.18, scale=18))
    prism(1.5, 1.4, 0.6, (-0.12, 0.12, 0.5), th)
    box(1.55, 0.06, 0.06, (-0.12, 0.12, 1.1), mat(C['thatch2']))
    box(0.02, 0.26, 0.38, (0.46, 0.05, 0.23), mat(C['dark']))
    box(0.02, 0.26, 0.14, (0.47, 0.05, 0.38), team())
    box(0.2, 0.02, 0.16, (-0.2, -0.385, 0.34), mat(C['dark']))
    sph(0.1, (0.7, -0.45, 0.12), mat(C['terracotta'], 0.6), scale=(1, 1, 1.15), seg=10)
    sph(0.075, (0.55, -0.62, 0.09), mat(C['terracotta'], 0.6), scale=(1, 1, 1.15), seg=10)
    palisade(-0.9, -0.9, -0.9, 0.9, 0.22, r=0.03, step=0.18)
    palisade(-0.9, 0.9, 0.9, 0.9, 0.22, r=0.03, step=0.18)


def b_storehouse():
    yard(2)
    th = TH()
    tim = TIM()
    for px in (-0.55, 0.25):
        for py in (-0.25, 0.55):
            cyl(0.06, 0.3, (px, py, 0.17), tim, verts=8)
    box(1.1, 1.1, 0.07, (-0.15, 0.15, 0.34), tim)
    cyl(0.5, 0.55, (-0.15, 0.15, 0.64), mat(C['mud'], noise=0.2, scale=18), verts=18)
    cyl(0.72, 0.6, (-0.15, 0.15, 1.2), th, r2=0.02, verts=18)
    box(0.02, 0.22, 0.3, (0.345, 0.15, 0.6), mat(C['dark']))
    for n, (px, py) in enumerate(((0.62, -0.5), (0.45, -0.68), (0.68, -0.72))):
        sph(0.12, (px, py, 0.13), mat(C['hay'], noise=0.2), scale=(1, 0.8, 1.0), seg=10)
    for n in range(3):
        cyl(0.055, 0.6, (-0.55, -0.7 + 0.11 * n, 0.09), tim, rot=(0, 90, 0), verts=8)
    cyl(0.055, 0.6, (-0.55, -0.645, 0.185), tim, rot=(0, 90, 0), verts=8)
    flag((0.72, 0.72, 0), h=1.05, rot=-45)


def b_barracks():
    yard(3)
    th = TH()
    tim = TIM()
    box(1.9, 1.05, 0.6, (-0.35, 0.72, 0.34), tim)
    prism(2.2, 1.45, 0.6, (-0.35, 0.72, 0.64), th)
    box(0.34, 0.02, 0.44, (-0.35, 0.19, 0.26), mat(C['dark']))
    for x in (-0.95, 0.25):
        cyl(0.15, 0.03, (x, 0.18, 0.42), team(), rot=(90, 0, 0), verts=14)
        sph(0.045, (x, 0.16, 0.42), mat(C['brass'], 0.4, metal=0.8), seg=8)
    palisade(-1.4, -1.4, -1.4, 1.4, 0.55)
    palisade(-1.4, 1.4, 1.4, 1.4, 0.55)
    palisade(1.4, 1.4, 1.4, -0.3, 0.55)
    palisade(-1.4, -1.4, 0.3, -1.4, 0.55)
    # weapon rack and training post
    box(0.7, 0.04, 0.04, (0.75, -0.2, 0.4), tim)
    for px in (0.42, 1.08):
        cyl(0.025, 0.42, (px, -0.2, 0.23), tim, verts=6)
    for n in range(4):
        g = empty((0.5 + n * 0.17, -0.25, 0.04), None, (-12, 0, 0))
        spear(g, length=0.95, grip=0.0)
    cyl(0.05, 0.6, (-0.6, -0.75, 0.32), tim, verts=8)
    box(0.05, 0.5, 0.05, (-0.6, -0.75, 0.48), tim)
    sph(0.09, (-0.6, -0.75, 0.68), mat(C['hay']), seg=8)
    flag((1.2, -0.95, 0), h=1.5, rot=-45)


def b_range():
    yard(3)
    th = TH()
    tim = TIM()
    for px in (-1.1, -0.1, 0.9):
        cyl(0.05, 0.75, (px, 0.5, 0.39), tim, verts=8)
        cyl(0.05, 0.5, (px, 1.25, 0.27), tim, verts=8)
    box(2.4, 1.1, 0.07, (-0.1, 0.85, 0.72), th, rot=(-17, 0, 0))
    box(2.2, 0.04, 0.45, (-0.1, 1.27, 0.26), tim)
    for n in range(3):
        g = empty((-0.8 + n * 0.3, 1.18, 0.5), None, (0, 0, 90))
        bow(g)
    # straw targets facing the yard
    for px, py in ((-0.9, -0.85), (-0.15, -1.0)):
        g = empty((px, py, 0), None, (0, 0, 20))
        cyl(0.27, 0.12, (0, 0, 0.42), mat(C['hay'], noise=0.25, scale=40), g, rot=(0, 90, 0), verts=18)
        cyl(0.18, 0.125, (0.004, 0, 0.42), mat(C['cloth']), g, rot=(0, 90, 0), verts=18)
        cyl(0.09, 0.13, (0.008, 0, 0.42), team(), g, rot=(0, 90, 0), verts=14)
        for a in (-20, 20):
            cyl(0.02, 0.5, (-0.1, a * 0.006, 0.22), tim, g, rot=(a, -14, 0), verts=5)
    for n in range(2):
        cyl(0.012, 0.3, (-0.9 + 0.05 * n, -0.85 + 0.04 * n, 0.5), mat(C['cloth']), rot=(0, 75, 20), verts=4)
    palisade(-1.4, -1.4, -1.4, 1.4, 0.26, r=0.03, step=0.2)
    palisade(1.4, 1.4, 1.4, 0.2, 0.26, r=0.03, step=0.2)
    sph(0.16, (0.9, -0.2, 0.14), mat(C['hay'], noise=0.2), scale=(1.3, 1, 0.9), seg=10)
    flag((1.2, -0.95, 0), h=1.4, rot=-45)


def b_stable():
    yard(3)
    th = TH()
    tim = TIM()
    for px in (-1.2, -0.4, 0.4, 1.2):
        for py in (0.15, 1.25):
            cyl(0.05, 0.75, (px, py, 0.4), tim, verts=8)
    box(2.5, 0.04, 0.6, (0, 1.27, 0.34), tim)
    box(0.04, 1.1, 0.6, (-1.22, 0.7, 0.34), tim)
    prism(2.75, 1.5, 0.5, (0, 0.7, 0.76), th)
    for px in (-0.4, 0.4):
        box(0.03, 1.0, 0.32, (px, 0.72, 0.2), tim)
    h = horse(None, coat='#6e4a30', loc=(-0.8, 0.75, 0), scale=0.9, cloth=False)
    h['root'].rotation_euler = (0, 0, R(-90)); pose_horse(h)
    h = horse(None, coat='#b9a68c', loc=(0.0, 0.75, 0), scale=0.9, cloth=False)
    h['root'].rotation_euler = (0, 0, R(-90)); pose_horse(h)
    box(0.42, 0.3, 0.26, (0.85, 0.75, 0.15), mat(C['hay'], noise=0.25, scale=40))
    box(0.42, 0.3, 0.24, (0.82, 0.72, 0.4), mat(C['hay'], noise=0.25, scale=40), rot=(0, 0, 12))
    box(0.9, 0.24, 0.16, (-0.5, -0.5, 0.1), tim)
    box(0.8, 0.16, 0.02, (-0.5, -0.5, 0.18), mat('#4a6f8a', 0.2))
    palisade(-1.4, -1.4, -1.4, 0.0, 0.3, r=0.03, step=0.2)
    palisade(-1.4, -1.4, 0.5, -1.4, 0.3, r=0.03, step=0.2)
    palisade(1.4, 1.4, 1.4, -0.4, 0.3, r=0.03, step=0.2)
    flag((1.2, -0.95, 0), h=1.4, rot=-45)


def b_elephantpen():
    yard(4)
    th = TH()
    tim = TIM()
    log = mat(C['dark'], noise=0.25)
    for a, b in (((-1.85, -1.85), (-1.85, 1.85)), ((-1.85, 1.85), (1.85, 1.85)), ((1.85, 1.85), (1.85, -0.2)), ((-1.85, -1.85), (0.2, -1.85))):
        palisade(*a, *b, 0.85, r=0.075, mt=log, step=0.19)
    for px, py in ((1.85, -0.3), (0.3, -1.85)):
        cyl(0.11, 1.3, (px, py, 0.65), tim, verts=10)
    box(2.3, 0.1, 0.1, (1.075, -1.075, 1.2), tim, rot=(0, 0, 45))
    for px in (-1.5, -0.3, 0.9):
        cyl(0.07, 1.5, (px, 0.5, 0.75), tim, verts=8)
        cyl(0.07, 1.15, (px, 1.6, 0.58), tim, verts=8)
    box(2.9, 1.5, 0.08, (-0.3, 1.05, 1.36), th, rot=(-17, 0, 0))
    e = elephant(None, loc=(-0.4, -0.35, 0), scale=0.82, cloth=False)
    e['root'].rotation_euler = (0, 0, R(-35)); pose_elephant(e)
    sph(0.3, (0.9, 0.2, 0.2), mat(C['hay'], noise=0.2), scale=(1.3, 1, 0.8), seg=10)
    sph(0.22, (-1.3, 0.9, 0.16), mat(C['hay'], noise=0.2), scale=(1.3, 1, 0.8), seg=10)
    flag((1.65, -0.75, 0), h=1.7, rot=-45)
    flag((0.75, -1.65, 0), h=1.7, rot=-45)


def b_tower():
    yard(2)
    th = TH()
    tim = TIM()
    box(1.1, 1.1, 0.55, (0, 0, 0.3), mat('#9a958a', 0.9, scale=5.0, brick='#7d7a72'))
    for px in (-0.4, 0.4):
        for py in (-0.4, 0.4):
            cyl(0.055, 1.5, (px * 0.9, py * 0.9, 1.3), tim, verts=8)
    box(0.9, 0.04, 0.05, (0, -0.37, 1.0), tim, rot=(0, 35, 0)); box(0.04, 0.9, 0.05, (0.37, 0, 1.0), tim, rot=(35, 0, 0))
    box(1.2, 1.2, 0.07, (0, 0, 1.5), tim)
    for s in (-1, 1):
        box(1.2, 0.03, 0.2, (0, s * 0.58, 1.66), tim)
        box(0.03, 1.2, 0.2, (s * 0.58, 0, 1.66), tim)
    box(0.03, 0.5, 0.18, (0.6, 0, 1.66), team())
    box(0.5, 0.03, 0.18, (0, -0.6, 1.66), team())
    cyl(0.95, 0.55, (0, 0, 2.3), th, r2=0.02, verts=4, rot=(0, 0, 45))
    flag((0, 0, 2.5), h=0.55, rot=-45)
    for n in range(7):
        box(0.03, 0.26, 0.03, (0.62, -0.25, 0.15 + n * 0.2), tim)
    for py in (-0.37, -0.13):
        box(0.03, 0.03, 1.5, (0.62, py, 0.76), tim)


def b_farm():
    box(2.9, 2.9, 0.03, (0, 0, 0.015), mat('#57472f', noise=0.25, scale=12))
    bund = mat(C['earth'], noise=0.2)
    for s in (-1, 1):
        box(2.95, 0.12, 0.08, (0, s * 1.42, 0.04), bund)
        box(0.12, 2.95, 0.08, (s * 1.42, 0, 0.04), bund)
    g1 = mat('#6f9a3a', noise=0.3, scale=50)
    g2 = mat('#8aa845', noise=0.3, scale=50)
    for n in range(11):
        y = -1.2 + n * 0.24
        box(2.55, 0.09, 0.13, (0, y, 0.085), g1 if n % 2 else g2)
    box(2.6, 0.1, 0.02, (0, 0.02, 0.035), mat('#4a6f8a', 0.2))


def b_foundation(n):
    yard(n)
    tim = TIM()
    e = n / 2 - 0.25
    for px in (-e, e):
        for py in (-e, e):
            cyl(0.045, 0.5, (px, py, 0.27), tim, verts=7)
    for s in (-1, 1):
        box(2 * e, 0.035, 0.035, (0, s * e, 0.3), mat(C['cloth']))
        box(0.035, 2 * e, 0.035, (s * e, 0, 0.3), mat(C['cloth']))
    k = n / 3
    for px in (-0.45 * k, 0.45 * k):
        cyl(0.05, 0.9, (px, 0.3 * k, 0.47), tim, verts=7)
        cyl(0.05, 0.9, (px, -0.2 * k, 0.47), tim, verts=7)
    box(1.0 * k, 0.06, 0.06, (0, 0.3 * k, 0.9), tim)
    box(1.0 * k, 0.06, 0.06, (0, -0.2 * k, 0.9), tim)
    for i in range(4):
        box(0.7, 0.1, 0.04, (0.3 * k + 0.03 * i, -0.55 * k, 0.07 + 0.045 * i), tim, rot=(0, 0, 8 * i))
    for i in range(5):
        box(0.16, 0.09, 0.07, (-0.5 * k + 0.17 * (i % 3), -0.6 * k + 0.1 * (i // 3), 0.08 + 0.07 * (i // 3)), mat(C['brick'], noise=0.2))


BUILDINGS = {'town': (4, b_town), 'house': (2, b_house), 'storehouse': (2, b_storehouse), 'barracks': (3, b_barracks),
             'range': (3, b_range), 'stable': (3, b_stable), 'elephantpen': (4, b_elephantpen), 'tower': (2, b_tower),
             'farm': (3, b_farm), 'foundation2': (2, lambda: b_foundation(2)), 'foundation3': (3, lambda: b_foundation(3)),
             'foundation4': (4, lambda: b_foundation(4))}


def render_static(name, n, fn, extra_top=0):
    w = n * 128 + 64
    h = n * 64 + 32 + int(190 + n * 40) + extra_top
    ax, ay = w // 2, h - n * 32 - 16
    reset(w, h, ax, ay)
    bpy.context.scene.cycles.samples = 64
    fn()
    path = os.path.join(OUT, name + '.png')
    render(path)
    Image.open(path).save(path, optimize=True)
    return dict(file=name + '.png', w=w, h=h, ax=ax, ay=ay)


# ---------------------------------------------------------------- map resources
def n_tree(v):
    trunk = mat('#5b4330', noise=0.25, scale=30, bump=0.4)
    leaves = [mat(C[k], 0.9, noise=0.35, scale=22, bump=0.8) for k in ('leaf1', 'leaf2', 'leaf3')]
    if v == 3:  # palmyra palm
        cyl(0.07, 1.45, (0, 0, 0.72), trunk, r2=0.05, verts=8, rot=(3, 4, 0))
        top = empty((0.05, -0.04, 1.45))
        for k in range(9):
            g = empty((0, 0, 0), top, (0, 0, k * 40))
            sph(0.3, (0.3, 0, -0.02 - 0.03 * (k % 2)), leaves[k % 2], g, scale=(1.1, 0.42, 0.1), rot=(0, 28 + 10 * (k % 3), 0), seg=8)
        sph(0.1, (0, 0, 0), leaves[2], top, seg=8)
        return
    hgt = [0.75, 0.9, 0.62][v]
    cyl(0.085, hgt, (0, 0, hgt / 2), trunk, r2=0.055, verts=8, rot=(4 * (v - 1), 3, 0))
    blobs = [
        [(0, 0, 1.05, 0.42), (0.25, 0.1, 0.9, 0.3), (-0.22, -0.12, 0.92, 0.3), (0.05, -0.25, 0.85, 0.27), (-0.05, 0.22, 1.2, 0.26)],
        [(0, 0, 1.3, 0.38), (0.2, -0.15, 1.05, 0.33), (-0.24, 0.1, 1.1, 0.32), (0.05, 0.2, 1.45, 0.25), (-0.1, -0.2, 0.9, 0.24)],
        [(0, 0, 0.9, 0.4), (0.3, 0.0, 0.8, 0.28), (-0.28, 0.05, 0.78, 0.29), (0.0, -0.28, 0.75, 0.26), (0.05, 0.1, 1.12, 0.27)],
    ][v]
    for k, (x, y, z, r) in enumerate(blobs):
        ico(r, (x, y, z), leaves[(k + v) % 3], scale=(1, 1, 0.82), rot=(k * 31, k * 17, k * 53))


def n_berry():
    leaves = [mat(C[k], 0.9, noise=0.35, scale=22, bump=0.8) for k in ('leaf1', 'leaf2')]
    fruit = mat('#e08a1e', 0.5)
    for k, (x, y, r) in enumerate(((0, 0, 0.3), (0.26, 0.12, 0.22), (-0.24, -0.1, 0.24), (0.05, -0.27, 0.2), (-0.08, 0.26, 0.2))):
        ico(r, (x, y, r * 0.75), leaves[k % 2], scale=(1, 1, 0.8), rot=(k * 31, k * 17, 0))
    import random
    rnd = random.Random(7)
    for k in range(16):
        a, rr = rnd.random() * 6.28, 0.12 + rnd.random() * 0.26
        sph(0.04, (math.cos(a) * rr, math.sin(a) * rr, 0.2 + rnd.random() * 0.24), fruit, seg=6)


def n_rocks(kind):
    import random
    rnd = random.Random(3 if kind == 'stone' else 5)
    if kind == 'stone':
        mats = [mat('#9a968d', 0.9, noise=0.25, scale=14, bump=0.6), mat('#7f7b74', 0.9, noise=0.25, scale=14, bump=0.6)]
    else:
        mats = [mat('#4b4443', 0.6, noise=0.3, scale=18, bump=0.6, metal=0.3), mat('#8a4a2c', 0.8, noise=0.3, scale=18, bump=0.6)]
    for k, (x, y, r) in enumerate(((0, 0.05, 0.3), (0.28, -0.1, 0.2), (-0.27, -0.05, 0.22), (0.02, -0.3, 0.16), (-0.1, 0.3, 0.17), (0.25, 0.25, 0.13))):
        ico(r, (x, y, r * 0.55), mats[k % 2], scale=(1, 0.9, 0.8 + rnd.random() * 0.4), rot=(rnd.random() * 90, rnd.random() * 90, rnd.random() * 90), sub=1, smooth=False)
    if kind == 'iron':
        for k in range(7):
            a, rr = rnd.random() * 6.28, rnd.random() * 0.3
            ico(0.04, (math.cos(a) * rr, math.sin(a) * rr, 0.22 + rnd.random() * 0.14), mat('#b9bec4', 0.25, metal=1), sub=1, smooth=False)


NODES = {'tree0': lambda: n_tree(0), 'tree1': lambda: n_tree(1), 'tree2': lambda: n_tree(2), 'tree3': lambda: n_tree(3),
         'berry': n_berry, 'stone': lambda: n_rocks('stone'), 'iron': lambda: n_rocks('iron')}


# ---------------------------------------------------------------- main
def main():
    mpath = os.path.join(OUT, 'manifest.json')
    man = json.load(open(mpath)) if os.path.exists(mpath) else {}
    for k in ('units', 'buildings', 'nodes'):
        man.setdefault(k, {})
    want = lambda n: 'all' in WHAT or n in WHAT
    for name in UNITS:
        if want(name):
            man['units'][name] = render_unit(name)
            print('rendered', name, flush=True)
    for name, (n, fn) in BUILDINGS.items():
        if want(name):
            man['buildings'][name] = render_static(name, n, fn)
            print('rendered', name, flush=True)
    for name, fn in NODES.items():
        if want(name):
            man['nodes'][name] = render_static(name, 1, fn)
            print('rendered', name, flush=True)
    if os.path.exists(TMP):
        os.remove(TMP)
    # merge with whatever a parallel run wrote meanwhile
    cur = json.load(open(mpath)) if os.path.exists(mpath) else {}
    for k in ('units', 'buildings', 'nodes'):
        cur.setdefault(k, {}).update(man[k])
    json.dump(cur, open(mpath, 'w'), indent=1, sort_keys=True)


main()
