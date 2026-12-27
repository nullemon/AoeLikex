"""The robbers of the lesson "First Steps"; footheroes.py asks this file for their dress.

Nobody real is meant: no people, place or faith is shown. All of it is ours: odd pieces of worn cloth that do not match, shaggy hair with a strip of rag tied round the brow, a short knobbed club and a small round shield of raw hide with
one wooden knob in the middle (never four bosses, which could be read as a cross). A knotted rag at the waist takes the owner's colour, so that friend and foe are told apart."""
from core import *
import people as pe
from people import edged, C, TEAM

DUST, MUD, MOSS, CLAY, ASH = '#8f7f62', '#4c3b28', '#6d6a44', '#8a5236', '#a89878'


def patched(cloth, *patches):
    """Worn cloth with square patches of other cloth, stitched round. patches: (middle round him 0..1, middle down, half width, half height, colour)."""
    def f(u, d):
        for x, y, w, h, c in patches:
            a, b = abs((u - x + .5) % 1 - .5) / w, abs(d - y) / h
            if max(a, b) < 1: return C(MUD) if max(a, b) > .80 else C(c)
        k = math.sin(u * 23 + d * 31) * math.sin(u * 9 - d * 47); return C(cloth) * (.80 if k > .55 else 1.08 if k < -.6 else 1)
    return f


FOOT_GEAR = dict(robber=dict(skin='#9c6640', torso='tunic', coat=patched(MOSS, (.06, .10, .045, .034, CLAY), (.40, .06, .05, .030, ASH), (.62, .13, .06, .030, CLAY), (.90, .17, .04, .030, ASH)), skirt=patched(MOSS, (.12, .05, .04, .026, ASH), (.70, .05, .05, .026, CLAY)),
                             sleeve=edged(CLAY, (.010, MUD)), dhoti=patched(DUST, (.10, .10, .05, .035, CLAY), (.55, .06, .05, .03, MOSS), (.80, .14, .05, .03, ASH)), nopleat=True, hem=.215, beard=None, tache='droop', hat=None, trim='#7d6a4c', shins='wrap', wrap=('#8d7c60', MUD), barefoot=False))


def club(ha):
    """A short club: a crooked branch, thicker towards its end, with a few knots and a grip of cord."""
    g = joint(ha, (0, 0, -.018)); wood, dark, cord = mat('#7a5230', .85), mat('#573820', .85), mat('#a58a5c', .9)
    rows = [(-.075, 0, .014), (-.02, 0, .0155), (.08, .003, .0170), (.18, -.004, .0215), (.27, .003, .0275), (.34, .006, .0350), (.385, .004, .0365), (.415, .002, .0230)]
    for (a, z, r), (b, w, q) in zip(rows, rows[1:]): tube([(a, 0, z), ((a + b) / 2, 0, (z + w) / 2), (b, 0, w)], [r, (r + q) / 2, q], wood, g, seg=9)
    for x, y, z in ((.20, .017, .008), (.29, -.020, .010), (.335, .012, .030), (.365, .020, -.022), (.25, .004, -.024)): ball(.0125, dark, g, (x, y, z), seg=8)
    for x in (-.048, -.028, .028, .048): tube([(x, .0165 * math.cos(a), .0165 * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12))], .0045, cord, g, closed=True, seg=5)
    return g


def hide_shield(g, r=.128):
    """A small round shield of raw hide, blotched, laced to its rim with thongs; one plain wooden knob."""
    n, m = 40, 9; put = lambda a, h, b: (a, h, b); v, c, f = [put(0, .038, 0)], [C('#8b6440')], []
    for q in range(1, m + 1):
        for k in range(n):
            a, u = 2 * math.pi * k / n, q / m; rr = r * u * (1 + (.030 * math.sin(3 * a + 1) + .018 * math.sin(7 * a)) * u); v.append(put(rr * math.cos(a), .038 * (1 - u * u), rr * math.sin(a)))
            spot = math.sin(4.1 * u * math.cos(a) + 1.3) * math.sin(3.7 * u * math.sin(a) - .6); c.append(C('#4e3624') if u > .92 else C('#6b492e') if spot > .30 else C('#a57c52') if spot < -.45 else C('#8b6440'))
    for k in range(n):
        f.append((0, 1 + k, 1 + (k + 1) % n))
        for q in range(m - 1): a, b = 1 + q * n + k, 1 + q * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .8, vcol=True), g, cols=c); ball(.024, mat('#5a3d24', .8), g, put(0, .036, 0), (1, .8, 1), seg=12)
    for k in range(13): a = 2 * math.pi * k / 13; ball(.0070, mat('#d0b684', .8), g, put(r * .83 * math.cos(a), .015, r * .83 * math.sin(a)), seg=6)


def dress(J, sp, pel, hd, sash, bare):
    """The odd pieces: a knotted rag at the waist, a strip of another cloth over one shoulder, shaggy hair with a strip of cloth tied round the brow. Nothing on him shines."""
    bare(hd); gold = mat('#f0b030', .3, .6)
    for q in [o for o in J['root'].children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0] == gold]: bpy.data.objects.remove(q)
    sash(pel, TEAM, TEAM, .62); jet, rag, dark = mat('#1b120d', .95), mat('#a5916c', .95), mat('#7d6a4c', .95)
    pat = lambda x, d: C(MUD) if x < .08 or x > .92 else C('#9a7a50') * (.85 if math.sin(d * 60) > .6 else 1)
    pe.ribbon([_on(a, z, g) for a, z, g in ((46, .020, .030), (48, .120, .022), (58, .190, .018), (76, .246, .018), (98, .268, .018), (124, .244, .022), (142, .180, .026), (150, .100, .030))], .085, pat, sp, .013, 3, nx=17)
    ball(.079, jet, hd, (-.014, 0, .040), (.98, .92, .86), seg=22)
    for k in range(26):      # tufts standing off on all sides, longer at the nape
        a = 2 * math.pi * (k * .382 % 1); up = .035 + .070 * ((k * .618) % 1); c, s = math.cos(a), math.sin(a); r = math.sqrt(max(.05, 1 - ((up - .040) / .072) ** 2)); long = .040 if c < -.2 else .022
        if c > .55 and up < .075: continue
        tube([(-.014 + .070 * r * c, .066 * r * s, up), (-.014 + (.078 * r + .008) * c, (.074 * r + .008) * s, up - long * .3), (-.016 + (.080 * r + .010) * c, (.076 * r + .010) * s, up - long)], [.012, .010, .003], jet, hd, seg=6)
    for y in (-.030, .0, .032): tube([(-.082, y, .010), (-.094, y * 1.2, -.030), (-.092, y * 1.3, -.070)], [.016, .013, .004], jet, hd, seg=6)
    for z, m, r in ((.046, rag, .0110), (.032, dark, .0085)): tube(pe.ringpts(.085, .077, z, .010, n=28, cx=-.008), r, m, hd, closed=True, seg=7)
    ball(.017, rag, hd, (-.094, .020, .034), (.9, 1, 1), seg=10)
    for y, l in ((.012, .085), (.040, .060)): tube([(-.096, y, .030), (-.112, y * 1.4, -.005), (-.112, y * 1.6, .030 - l)], [.010, .013, .008], rag, hd, seg=7)


from kakatiya import on as _on
