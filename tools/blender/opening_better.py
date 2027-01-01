"""Better looks for three scenes of the opening film. Movement, timing and camera are those of opening_gate.py and opening_film.py, which stay as they are; this file lays new things over them.

    CAST=<dir> W=1920 SAMPLES=64 python3 tools/blender/opening_better.py <out> gate 95          the festive elephant in the gate (opening_better_gate.py): 0-143
    CAST=<dir> W=1920 SAMPLES=64 python3 tools/blender/opening_better.py <out> horses 27        the gallop over grass (opening_better_field.py): 0-95
    CAST=<dir> W=1920 SAMPLES=64 python3 tools/blender/opening_better.py <out> elephant 30      the war elephant on the same field: 0-95

Pictures: <out>/<scene>/0000.png ...; what exists is not drawn again. GPU=1 draws on the graphics card. PART=x0,x1,y0,y1 (0 to 1, y from below) draws only that part.
VIEW=feet looks at the elephant in the gate from low down and further back: a look for testing, not for the film. OLD=1 draws the old look.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 4: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def card(s):
    """The graphics card, if one is asked for and there."""
    import bpy
    if os.environ.get('GPU', '0') != '1': return
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); L = [d for d in p.devices if d.type == kind]
        for d in p.devices: d.use = d.type == kind
        if L: s.cycles.device = 'GPU'; s.cycles.denoising_use_gpu = True; print('draws on', kind, L[0].name, flush=True); return
    print('no graphics card found, the processor draws', flush=True)


def shutter(OF, **own):
    """Takes the place of opening_film.shoot: last settings just before the picture is drawn."""
    old = OF.shoot
    def shoot(p):
        import bpy
        s = bpy.context.scene; card(s); part = os.environ.get('PART')
        if part: r = s.render; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, part.split(','))
        for k, v in own.items(): v(s)
        if os.environ.get('KEEP'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['KEEP'])
        old(p)
    return shoot


if __name__ == '__main__':
    out, what, span = sys.argv[1:4]; frames = []
    for q in span.split(','): a, _, z = q.partition('-'); frames += range(int(a), int(z or a) + 1, int(os.environ.get('STEP', 1)))
    os.environ.setdefault('CAST', os.path.join(os.path.abspath(out), 'cast')); os.makedirs(os.environ['CAST'], exist_ok=True); sys.argv = ['opening_film', 'draw', out, what, span]
    if what == 'gate':
        sys.argv = ['opening_gate', 'draw', out, span]; import opening_better_gate as Q
    else: import opening_better_field as Q
    Q.draw(what, frames)
