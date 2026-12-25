"""Living animals, built like our horse: a true skeleton, muscles fused into one seamless skin that the joints bend, hooves that stay where they are planted.

    python3 tools/blender/beasts.py <outdir> <name>:<d>      renders every frame in one direction (0..7) to <outdir>/<name>_<d>.npz; the eight jobs may run on different computers
    python3 tools/blender/beasts.py <outdir> <name>:pack     when all eight are there: one palette for all, <outdir>/<name>.png and .json (the format js/life.js reads)
    python3 tools/blender/beasts.py <outdir> <name>          the same in one go, for testing
    python3 tools/blender/beasts.py <outdir> <name> look     quick pictures of the gaits without rendering, and the measurements (see beasts_look.py)
    python3 tools/blender/beasts.py <outdir> install         copies the finished sheets to assets/sprites/life_<name>.png and life.json
DIRS=0,1 and ANIM=walk,run render only some directions and movements while testing.

One table per kind (CHITAL below) says everything about its body; moves_beasts.py says how it moves. Everything else is shared.
Sizes: the withers are one unit high. The animal looks along +X, Z is up, +Y its left. Angles are degrees seen from its right side: positive lifts the
nose and swings a hanging leg forward. Bones of a leg are given as true directions: degrees forward of straight down.
Direction d means: turned d x 45 degrees, anticlockwise seen from above, from map +x (towards the lower right of the screen).
"""
from core import *
from core import OUT, WHAT, SPR, TMP
from horse import solid, lump, step
from mathutils.kdtree import KDTree
from mathutils import noise as pn
from PIL import ImageFilter

LEGS = ('FL', 'FR', 'RL', 'RR')
SIZE = .75            # rendered larger than it appears, then brought down, exactly as the horsemen are
lean = lambda a, b: math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))
C_ = lambda h: np.array(lin(h))


# ------------------------------------------------------------------ the chital stag
# After photographs and Muybridge's deer: chest a little over two fifths of the height, legs below the elbow a little under three fifths, the hock well above
# the knee, thigh short and full, shank long, rump rounded and as high as the withers, belly rising to the flank, the stag's neck thick and set low.
CHITAL = dict(
    tall=.63, vox=.0072,
    # joints of the standing animal (ahead, up) and how far to the side
    fore=((.180, .900), (.318, .668), (.200, .560), (.216, .322), (.220, .112), (.258, .016)), fy=.080,      # top of the blade, shoulder, elbow, knee, fetlock, hoof
    hind=((-.318, .805), (-.190, .612), (-.418, .388), (-.412, .128), (-.374, .016)), hy=.086,               # hip, stifle, hock, fetlock, hoof
    fr=(.105, .085, .050, .030, .030), hr=(.150, .062, .034, .032),                                             # how thick the flesh is round each bone
    spine=((.0, .84), (.03, .87), (-.20, .88)), waist=(.02, .15, -.10, -.27),                                  # turning points of trunk, chest, hips; where the chest and hips begin to follow
    neck=((.250, .840), (.350, .980), (.446, 1.120)), poll=(.524, 1.245), dock=(-.478, .905), taill=.20,
    # trunk: x, z, half width, half depth
    trunk=[(-.500, .840, 0.034, .050), (-.476, .835, 0.088, .100), (-.415, .830, 0.133, .142), (-.310, .842, 0.151, .154), (-.185, .828, 0.145, .166), (-.045, .796, 0.156, .194),
           (.100, .778, 0.156, .212), (.215, .778, 0.127, .216), (.300, .772, 0.097, .178), (.355, .762, 0.068, .122), (.386, .752, 0.034, .062)],
    throat=[(.150, .810, .080, .180), (.268, .880, .080, .182), (.366, .995, .070, .148), (.442, 1.108, .060, .116), (.498, 1.205, .052, .092), (.526, 1.262, .044, .068)],
    # head: along the face from the poll, forehead side, jaw side, half width; the way the face points
    face=(.72, -.694), skull=[(-.044, .028, -.034, .030), (.010, .054, -.062, .050), (.066, .060, -.086, .060), (.120, .054, -.090, .057), (.180, .041, -.066, .042), (.240, .034, -.047, .0345),
                              (.298, .032, -.043, .0355), (.334, .023, -.038, .031), (.354, .004, -.026, .018)],
    eye=(.098, .022, .0565, .0180), nostril=(.334, .009, .022), ear=dict(at=(-.006, .016, .050), to=(-.78, .36, .62), long=.245, wide=.062), headlen=.354,
    foreleg=[(.318, .770, .028, .066), (.284, .678, .040, .080), (.232, .592, .045, .074), (.206, .535, .039, .058), (.207, .460, .032, .046), (.212, .395, .0255, .034), (.216, .345, .0260, .031), (.219, .318, .0275, .0325),
             (.219, .280, .0225, .0265), (.220, .220, .0200, .0240), (.220, .155, .0205, .0255), (.222, .115, .0265, .0310), (.235, .083, .0215, .0235), (.247, .056, .0250, .0270)],
    hindleg=[(-.330, .905, .042, .085), (-.318, .805, .060, .138), (-.280, .705, .062, .138), (-.272, .628, .055, .124), (-.300, .560, .045, .088), (-.340, .490, .034, .054), (-.386, .430, .0265, .039), (-.410, .390, .0265, .038),
             (-.415, .345, .0230, .0315), (-.414, .270, .0205, .0270), (-.413, .190, .0205, .0270), (-.412, .133, .0265, .0320), (-.398, .100, .0215, .0245), (-.385, .062, .0250, .0275)],
    hoof=(.0170, .036, .064), dew=.0115,
    # muscles on both sides: x, y, z, half sizes long, across, deep, tilt
    muscles=[(.262, .077, .800, .150, .040, .062, 60), (.318, .062, .705, .062, .038, .046, -35), (.245, .086, .655, .112, .044, .062, 42), (.312, .035, .676, .080, .040, .050, 66),      # blade, point of the shoulder, upper arm, breast
             (-.320, .077, .885, .135, .062, .082, -10), (-.388, .075, .775, .140, .046, .080, 80), (-.245, .086, .715, .135, .048, .080, 62), (-.02, .073, .745, .200, .076, .120, 4),   # croup, buttock, thigh, ribs
             (-.432, .086, .405, .032, .0165, .0190, 66), (-.200, .086, .618, .040, .032, .044, 60)],                                                                               # point of the hock, stifle
    ridge=[(.170, .935, .120, .040, .046, -8)],                                                                                                                                        # withers
    antler=dict(size=.84, at=(.004, .050, .032), beam=[(0, 0, 0), (-.045, .028, .060), (-.135, .085, .150), (-.200, .150, .275), (-.200, .190, .410), (-.150, .195, .530), (-.090, .165, .620)], thick=(.0370, .0310, .0285, .0265, .0235, .0185, .0070),
                tines=[([(-.004, .012, .022), (.050, .035, .055), (.095, .050, .115), (.108, .048, .185)], (.0240, .0200, .0150, .0055)), ([(-.203, .180, .370), (-.250, .160, .435), (-.268, .135, .515)], (.0205, .0155, .0055))]),
    coat='chital')

# ------------------------------------------------------------------ the humped cattle of India: cow and ox
# A deep narrow body on dry legs, sloping rump, a fold of skin from throat to breast, hanging ears, a long straight face; the hump sits on the withers.
CATTLE = dict(
    tall=.70, vox=.0100, px=(330, 290, 150, 190), colours=56, moves='cattle', nr=(.170, .150, .128), hr_=.105,
    fore=((.200, .945), (.392, .650), (.258, .525), (.270, .296), (.272, .108), (.318, .018)), fy=.112,
    hind=((-.365, .790), (-.225, .590), (-.455, .380), (-.456, .118), (-.408, .018)), hy=.124,
    fr=(.120, .100, .068, .042, .042), hr=(.165, .080, .048, .044),
    spine=((.0, .80), (.03, .84), (-.22, .85)), waist=(.02, .17, -.10, -.29),
    neck=((.290, .830), (.405, .880), (.510, .930)), poll=(.612, .978), dock=(-.548, .892), taill=.62, tailn=4,
    trunk=[(-.560, .835, .040, .050), (-.538, .840, .105, .098), (-.470, .838, .165, .140), (-.360, .818, .200, .180), (-.220, .772, .214, .226), (-.040, .738, .234, .258),
           (.130, .720, .224, .272), (.260, .722, .190, .264), (.350, .725, .150, .225), (.425, .715, .104, .165), (.462, .705, .048, .085)],
    throat=[(.170, .850, .100, .165), (.300, .850, .112, .192), (.410, .888, .100, .170), (.510, .932, .087, .144), (.585, .962, .077, .118), (.622, .990, .064, .082)],
    folds=[[(.612, .812, .015, .042), (.585, .755, .019, .090), (.545, .680, .022, .140), (.492, .592, .024, .152), (.425, .512, .026, .125), (.335, .445, .026, .080), (.225, .430, .022, .032)]],      # the dewlap, from the chin to between the forelegs
    dewlap=((.300, .500), (.620, .840)), hollows=[(-.170, .200, .870, .125, .016)],              # it swings beyond this line; the hollow of the flank before the hip bone
    face=(.60, -.80), skull=[(-.050, .030, -.036, .060), (.010, .058, -.076, .092), (.070, .062, -.108, .099), (.140, .054, -.118, .088), (.210, .045, -.098, .070), (.280, .038, -.076, .061),
                             (.332, .036, -.068, .066), (.370, .030, -.064, .066), (.390, .012, -.048, .050)],
    eye=(.124, .020, .0885, .0205), nostril=(.374, .008, .040), headlen=.392, mouth=(-.040, .20), ear=dict(at=(.016, -.004, .086), to=(-.12, -.66, .74), long=.305, wide=.062, droop=.24, face=(.80, .25, .10)),
    foreleg=[(.380, .750, .042, .080), (.345, .660, .058, .096), (.292, .575, .064, .092), (.263, .512, .058, .078), (.264, .440, .047, .060), (.268, .370, .038, .047), (.270, .325, .043, .050), (.274, .294, .045, .052),
             (.273, .250, .034, .040), (.272, .200, .029, .034), (.272, .145, .031, .037), (.274, .108, .041, .047), (.290, .078, .034, .039), (.306, .050, .040, .043)],
    hindleg=[(-.385, .890, .058, .100), (-.365, .790, .084, .154), (-.325, .690, .084, .158), (-.310, .615, .074, .142), (-.350, .545, .062, .122), (-.390, .485, .049, .086), (-.430, .425, .040, .058), (-.452, .384, .042, .056),
             (-.460, .340, .036, .046), (-.458, .270, .030, .039), (-.457, .180, .031, .039), (-.456, .118, .042, .048), (-.440, .085, .035, .038), (-.424, .052, .040, .042)],
    hoof=(.0275, .056, .072), dew=.0165,
    muscles=[(.285, .112, .790, .175, .054, .084, -57), (.392, .092, .680, .070, .048, .054, -35), (.312, .118, .630, .122, .056, .076, 42), (.385, .050, .620, .095, .056, .080, 60),
             (-.310, .112, .884, .125, .048, .050, -18), (-.385, .098, .855, .155, .078, .086, -12), (-.460, .092, .765, .172, .056, .082, 82), (-.300, .112, .695, .155, .062, .098, -55), (-.02, .118, .700, .225, .106, .165, 4),
             (-.482, .124, .402, .038, .0225, .0270, 66), (-.225, .120, .598, .050, .042, .056, 60), (-.508, .068, .850, .075, .034, .040, 62)],
    ridge=[(.205, .985, .130, .062, .070, -14), (-.18, .950, .260, .044, .040, 2)],
    antler=dict(size=.74, burr=.8, at=(-.022, .034, .062), beam=[(0, 0, 0), (.004, .070, .018), (-.035, .150, .070), (-.105, .200, .165), (-.150, .200, .280), (-.125, .172, .385), (-.070, .150, .450)], thick=(.0390, .0370, .0345, .0300, .0240, .0160, .0060), tines=[]),
    coat='grey')
LYRE = dict(CATTLE['antler'], size=1.)
UDDER = [(-.250, .490, .095, .092, .074, 8)]


def kind(S, hump=0, more=(), fine=1., **k):
    """Another animal of the same build. hump: how high it stands over the back; fine: how thick legs, barrel and head are."""
    T = {**S, **k}; h = hump; T['ridge'] = S['ridge'] + list(more); T['high'] = min(1, max(.25, (h - .03) / .15)); w = .098 + .06 * h
    # it grows out of the shoulders: broad below, rising slowly from the neck, steeper behind
    if h: T['folds'] = S['folds'] + [[(x, .900, w * a, b + c * h) for x, a, b, c in ((.470, .55, .070, .0), (.390, .80, .098, .24), (.310, .98, .110, .58), (.230, 1.08, .115, .90), (.155, 1.10, .115, 1.10), (.092, 1.05, .114, 1.14), (.040, .97, .110, .88), (-.008, .90, .104, .38), (-.060, .80, .098, .08), (-.150, .60, .085, .0))]]
    if fine != 1:
        for q in ('trunk', 'throat', 'foreleg', 'hindleg'): T[q] = [(a, b, c * fine, d * (fine if 'leg' in q else 1)) for a, b, c, d in S[q]]
        T['muscles'] = [(a, b * (.4 + .6 * fine), c, d, e * fine, g, h_) for a, b, c, d, e, g, h_ in S['muscles']]; T['skull'] = [(a, b, c, d * (.5 + .5 * fine)) for a, b, c, d in S['skull']]
    return T


SHORT = dict(CATTLE['antler'], size=.8, beam=[(0, 0, 0), (.002, .055, .012), (-.012, .105, .045), (.004, .125, .105), (.040, .110, .155)], thick=(.0360, .0330, .0270, .0190, .0060))
KINDS = {'chital': CHITAL, 'cow_a': kind(CATTLE, .085, UDDER, .90), 'cow_b': kind(CATTLE, .075, UDDER, .92, tall=.67, antler=SHORT, coat='red'), 'cow_c': kind(CATTLE, .085, UDDER, .90, tall=.69, coat='pied'),
         'ox': kind(CATTLE, .195, tall=.79, px=(400, 340, 182, 222), antler=LYRE, coat='white')}
# the hind: smaller and finer than the stag, no antlers, a slender neck, larger ears, a fuller belly
HIND = kind(CHITAL, 0, (), .92, tall=.565, vox=.0070, px=(240, 220, 112, 128), coat='hind', antler=None, nr=(.090, .072, .060), hr_=.062, ear=dict(CHITAL['ear'], at=(-.004, .012, .043), to=(-.66, .30, .70), long=.262, wide=.068))
HIND['throat'] = [(.150, .815, .070, .160), (.262, .888, .058, .134), (.362, 1.002, .046, .096), (.440, 1.112, .040, .076), (.500, 1.208, .038, .064), (.530, 1.262, .035, .054)]
HIND['trunk'] = [(x, z - (.008 if -.30 < x < .15 else 0), w, d + (.010 if -.30 < x < .15 else 0)) for x, z, w, d in HIND['trunk']]
HIND['skull'] = [(a, b * .94, c * .90, d * .94) for a, b, c, d in HIND['skull']]; HIND['eye'] = (.098, .021, .0520, .0185); HIND['nostril'] = (.334, .008, .020)
HIND['muscles'] = [(.240, .064, .805, .150, .032, .052, -58), (.310, .056, .705, .056, .032, .042, -35), *HIND['muscles'][2:3], (.300, .032, .690, .080, .038, .050, 70), *HIND['muscles'][4:6], (-.250, .076, .715, .135, .044, .080, -56), *HIND['muscles'][7:]]
KINDS['hind'] = HIND
for k_ in ('cow_a', 'cow_b', 'cow_c', 'ox'): KINDS[k_]['mush'] = 1
# the water buffalo: a barrel on short legs, no hump, no dewlap, a long low head, sickle horns that sweep back and up. He lies in the river: only what is above the water is seen
SICKLE = dict(size=1.05, burr=.9, at=(-.010, .020, .070), beam=[(.66 * x + .75 * z, y, .66 * z - .75 * x) for x, y, z in ((0, 0, 0), (-.045, .095, -.012), (-.130, .180, -.010), (-.235, .215, .035), (-.315, .190, .110), (-.335, .135, .190), (-.305, .085, .245))], thick=(.0480, .0470, .0430, .0370, .0290, .0190, .0070), tines=[])
BUFFALO = kind(CATTLE, 0, (), 1.10, tall=.74, px=(330, 260, 150, 150), moves='buffalo', coat='black', colours=40, antler=SICKLE, sunk=.665, face=(.66, -.75),
               folds=[[(.590, .850, .020, .040), (.500, .740, .030, .070), (.400, .640, .040, .080), (.300, .560, .040, .060)],
                      [(.480, .900, .060, .080), (.380, .915, .078, .098), (.270, .920, .085, .106), (.150, .920, .085, .104), (.030, .918, .082, .094), (-.100, .915, .080, .086), (-.200, .910, .075, .080)]],
               ear=dict(at=(.030, -.022, .092), to=(-.20, -.30, .93), long=.255, wide=.066, droop=.12, face=(.80, .25, .10)))
BUFFALO['throat'] = [(.120, .840, .095, .120), (.300, .850, .118, .160), *BUFFALO['throat'][2:]]; BUFFALO['ridge'] = [(-.18, .950, .300, .046, .044, 1), (-.400, .925, .130, .055, .045, -12)]; KINDS['buffalo'] = BUFFALO
# goats: the village goats of the Deccan and Rajputana. A deep barrel on strong legs, a short straight face with a beard, hanging ears, the tail up, horns that sweep back.
# The joints of the legs lie as in the deer, so the same steps fit them.
def small(fat, legs, deep, **k):
    T = {**CHITAL, 'ridge': [(.150, .935, .130, .046, .040, -6), (-.18, .935, .260, .044, .036, 1)], 'antler': None, 'moves': 'small', 'colours': 44, **k}
    T['trunk'] = [(x, z - deep * math.sin(math.pi * min(1, max(0, (x + .5) / .886))), w * fat, d + deep * math.sin(math.pi * min(1, max(0, (x + .5) / .886)))) for x, z, w, d in CHITAL['trunk']]
    for q in ('foreleg', 'hindleg'): T[q] = [(a, b, c * legs, d * legs) for a, b, c, d in CHITAL[q]]
    T['muscles'] = [(a, b * (.5 + .5 * fat), c, d, e * (.5 + .5 * legs), g, h) for a, b, c, d, e, g, h in CHITAL['muscles']]; T['hoof'] = (.0205, .042, .066); return T
GOAT = small(1.18, 1.22, .042, tall=.47, vox=.0088, px=(214, 190, 97, 112), nr=(.120, .098, .080), hr_=.062, neck=((.262, .845), (.345, .945), (.425, 1.055)), poll=(.500, 1.165), taill=.17,
             throat=[(.130, .830, .090, .165), (.255, .880, .088, .172), (.345, .965, .072, .140), (.420, 1.050, .060, .112), (.475, 1.125, .053, .092), (.502, 1.175, .045, .070)],
             face=(.70, -.714), headlen=.312, skull=[(-.042, .026, -.040, .036), (.010, .048, -.068, .052), (.062, .050, -.088, .059), (.112, .042, -.086, .053), (.162, .032, -.068, .042), (.212, .029, -.054, .037), (.262, .029, -.050, .038), (.294, .020, -.042, .034), (.312, .003, -.028, .020)],
             eye=(.092, .020, .0525, .0170), nostril=(.294, .008, .022), beard=(.235, .150, .030), ear=dict(at=(.006, .004, .052), to=(-.22, -.55, .80), long=.215, wide=.052, droop=.22, face=(.85, .30, .05)),
             horns_=1, antler=dict(size=1., burr=.72, at=(.010, .026, .026), beam=[(0, 0, 0), (-.026, .012, .062), (-.078, .030, .116), (-.146, .055, .146), (-.214, .085, .146)], thick=(.0250, .0235, .0200, .0140, .0050), tines=[]))
LONG_EARS = dict(GOAT['ear'], to=(-.05, -.90, .42), long=.285, wide=.056, droop=.10); BAG = [(-.235, .520, .072, .060, .058, 6)]
KINDS.update(goat_a=dict(GOAT, coat='goat_black'), goat_b=dict(GOAT, coat='goat_brown', ear=LONG_EARS, tall=.49, ridge=GOAT['ridge'] + BAG, antler=dict(GOAT['antler'], size=.72)), goat_c=dict(GOAT, coat='goat_white', tall=.45, ridge=GOAT['ridge'] + BAG, antler=dict(GOAT['antler'], size=.80)))
# sheep of the Deccan: long legs, wool on the trunk only, a bowed nose, hanging ears, a thin tail; the ram with horns that curl beside the cheeks
SHEEP = small(1.26, 1.16, .052, tall=.45, vox=.0088, px=(214, 184, 97, 106), nr=(.130, .108, .085), hr_=.066, neck=((.262, .840), (.345, .915), (.425, 1.000)), poll=(.500, 1.085), taill=.30, wool=.0105,
              throat=[(.130, .820, .100, .180), (.255, .860, .102, .190), (.345, .925, .088, .158), (.420, .990, .070, .122), (.475, 1.050, .058, .096), (.502, 1.092, .048, .072)],
              face=(.68, -.733), headlen=.320, skull=[(-.042, .026, -.040, .036), (.010, .050, -.068, .053), (.062, .060, -.086, .060), (.112, .060, -.084, .055), (.162, .054, -.068, .045), (.212, .046, -.056, .040), (.264, .036, -.052, .040), (.300, .020, -.042, .035), (.320, .000, -.028, .020)],
              eye=(.094, .018, .0540, .0165), nostril=(.300, .008, .022), ear=dict(at=(.010, -.006, .054), to=(-.14, -.72, .68), long=.225, wide=.052, droop=.18, face=(.85, .30, .05)))
CURL = dict(size=1., burr=.9, at=(.012, .022, .034), beam=[(0, 0, 0), (-.046, .030, .040), (-.110, .068, .024), (-.140, .100, -.046), (-.104, .125, -.112), (-.034, .140, -.118), (.014, .152, -.066)], thick=(.0360, .0360, .0330, .0290, .0240, .0170, .0055), tines=[])
KINDS.update(sheep_a=dict(SHEEP, coat='wool_pale'), sheep_b=dict(SHEEP, coat='wool_dark', tall=.485, antler=CURL))
# the blackbuck: finer than the deer, a level back, a short fine head; his horns are long open screws. The doe is fawn and has none
def screw(turns=3.6, long=.68, n=30):
    ax = Vector((-.40, .30, .87)).normalized(); a = ax.cross(Vector((0, 1, 0))).normalized(); b = ax.cross(a); g = lambda u: 2 * math.pi * turns * u; r = lambda u: .030 * min(1, u * 6) * (1 - .62 * u)
    return [tuple(ax * long * u + a * r(u) * math.cos(g(u)) + b * r(u) * math.sin(g(u))) for u in (i / (n - 1) for i in range(n))], tuple(.0260 * (1 - .74 * i / (n - 1)) for i in range(n))
def antelope(fat, **k):
    T = kind(CHITAL, 0, (), fat, vox=.0074, px=(240, 236, 112, 146), nr=(.090, .072, .058), hr_=.056, headlen=.292, moves='small', colours=44, taill=.15, ear=dict(CHITAL['ear'], at=(-.004, .008, .040), to=(-.62, .42, .62), long=.200, wide=.044), **k)
    T['throat'] = [(.150, .815, .070, .160), (.262, .888, .060, .140), (.362, 1.002, .049, .104), (.440, 1.112, .042, .082), (.500, 1.208, .038, .066), (.530, 1.262, .034, .054)]
    T['skull'] = [(-.040, .025, -.034, .030), (.008, .046, -.058, .046), (.056, .050, -.076, .054), (.104, .042, -.076, .049), (.152, .030, -.056, .036), (.202, .025, -.042, .030), (.246, .023, -.038, .029), (.276, .014, -.032, .025), (.292, .000, -.022, .015)]; T['eye'] = (.084, .019, .0500, .0175); T['nostril'] = (.274, .006, .017)
    T['trunk'] = [(x, z + (.006 if -.35 < x < .05 else 0), w, d) for x, z, w, d in T['trunk']]; return T
KINDS.update(buck=antelope(.94, tall=.56, coat='buck', antler=dict(size=1., burr=.8, at=(.020, .026, .030), beam=screw()[0], thick=screw()[1], tines=[])), doe=antelope(.86, tall=.52, coat='doe', antler=None))
# the village dog of India: lean, tawny, prick ears, the tail curled over the back
DOG = dict(CHITAL, tall=.36, vox=.0098, px=(190, 160, 88, 96), moves='small', coat='dog', colours=40, antler=None, paw=1, curl=.95,
    fore=((.165, .900), (.305, .665), (.172, .520), (.186, .205), (.198, .075), (.235, .016)), fy=.084, hind=((-.335, .800), (-.205, .560), (-.420, .265), (-.402, .075), (-.360, .016)), hy=.088,
    fr=(.105, .085, .050, .034, .034), hr=(.150, .066, .036, .036), spine=((.0, .80), (.03, .83), (-.20, .85)), neck=((.255, .850), (.335, .935), (.405, 1.020)), poll=(.470, 1.100), dock=(-.480, .880), taill=.20, nr=(.110, .092, .078), hr_=.070,
    trunk=[(-.500, .830, .030, .045), (-.470, .820, .080, .095), (-.400, .805, .112, .138), (-.300, .805, .118, .145), (-.180, .800, .112, .142), (-.040, .765, .124, .180), (.100, .735, .132, .212), (.210, .728, .120, .218), (.300, .735, .094, .176), (.355, .745, .064, .115), (.385, .750, .030, .055)],
    throat=[(.130, .815, .085, .155), (.250, .870, .085, .155), (.335, .945, .072, .124), (.405, 1.020, .064, .102), (.455, 1.080, .058, .088), (.480, 1.115, .050, .068)],
    face=(.86, -.51), headlen=.318, skull=[(-.050, .030, -.045, .050), (.010, .057, -.082, .074), (.066, .061, -.094, .082), (.118, .049, -.090, .073), (.158, .026, -.084, .053), (.206, .013, -.074, .044), (.256, .008, -.064, .039), (.296, .001, -.050, .034), (.318, -.010, -.038, .021)],
    eye=(.124, .028, .0540, .0150), nostril=(.302, -.001, .013), ear=dict(at=(.015, .040, .052), to=(-.10, .90, .30), long=.160, wide=.046, droop=0., face=(.85, .40, -.05)),
    foreleg=[(.300, .760, .030, .070), (.265, .670, .044, .085), (.205, .580, .048, .075), (.178, .510, .041, .056), (.180, .430, .035, .044), (.183, .350, .030, .036), (.185, .270, .028, .032), (.186, .205, .030, .034), (.190, .140, .027, .030), (.200, .080, .031, .034), (.216, .044, .034, .032)],
    hindleg=[(-.350, .890, .045, .085), (-.335, .790, .062, .130), (-.290, .680, .064, .130), (-.262, .590, .056, .112), (-.290, .500, .044, .080), (-.340, .410, .033, .052), (-.388, .325, .027, .040), (-.415, .265, .027, .040), (-.414, .190, .025, .030), (-.406, .110, .027, .030), (-.386, .050, .032, .032)],
    hoof=(.020, .042, .060), dew=.010,
    muscles=[(.235, .078, .790, .140, .034, .060, -58), (.300, .062, .680, .055, .034, .044, -35), (.235, .086, .620, .100, .038, .056, 42), (.300, .030, .680, .070, .036, .050, 66), (-.330, .072, .860, .120, .050, .066, -14), (-.290, .086, .690, .150, .046, .088, -62), (-.385, .070, .740, .110, .040, .066, 80), (.0, .070, .740, .200, .064, .120, 4), (-.440, .088, .285, .030, .014, .017, 60)],
    ridge=[(.150, .925, .120, .046, .040, -8)])
KINDS['dog'] = DOG
# the grey langur: long limbs, a round head with a black face, a tail longer than himself, carried in a high bow; sitting it lies behind him
LANGUR = dict(CHITAL, tall=.38, vox=.0098, px=(220, 200, 108, 130), moves='small', coat='langur', colours=40, antler=None, paw=1, bow=1.,
    fore=((.150, .900), (.262, .775), (.195, .470), (.222, .115), (.250, .036), (.318, .018)), fy=.088, hind=((-.305, .800), (-.165, .465), (-.345, .112), (-.285, .036), (-.215, .018)), hy=.086,
    fr=(.090, .070, .046, .034, .034), hr=(.120, .060, .036, .036), spine=((.0, .82), (.03, .85), (-.20, .85)), neck=((.225, .880), (.280, .940), (.325, 1.000)), poll=(.365, 1.050), dock=(-.425, .880), taill=.20, nr=(.105, .095, .085), hr_=.105,
    trunk=[(-.440, .830, .035, .050), (-.410, .825, .085, .100), (-.330, .815, .108, .135), (-.200, .815, .105, .135), (-.040, .805, .110, .145), (.100, .800, .118, .156), (.200, .805, .108, .150), (.280, .820, .078, .115), (.330, .830, .040, .060)],
    throat=[(.120, .850, .085, .120), (.225, .885, .082, .120), (.290, .950, .072, .100), (.340, 1.010, .066, .088), (.370, 1.050, .055, .070)],
    face=(.90, -.436), headlen=.200, skull=[(-.085, .045, -.060, .055), (-.045, .088, -.085, .088), (.005, .104, -.095, .101), (.055, .098, -.096, .100), (.095, .070, -.088, .082), (.130, .032, -.078, .059), (.162, .008, -.070, .046), (.190, -.014, -.055, .028)],
    eye=(.112, .034, .0360, .0135), nostril=(.176, -.008, .012), ear=dict(at=(.000, .010, .088), to=(-.12, .22, .95), long=.075, wide=.034, droop=0., face=(.90, .20, .0)),
    foreleg=[(.262, .840, .032, .066), (.258, .765, .046, .074), (.232, .660, .044, .056), (.208, .560, .038, .046), (.196, .470, .036, .042), (.204, .370, .036, .042), (.213, .260, .030, .034), (.221, .160, .025, .028), (.226, .100, .027, .028), (.248, .050, .034, .026), (.296, .030, .034, .019), (.330, .022, .024, .014)],
    hindleg=[(-.325, .860, .050, .085), (-.300, .775, .062, .108), (-.250, .665, .060, .090), (-.200, .560, .052, .068), (-.172, .470, .045, .054), (-.215, .375, .042, .054), (-.272, .260, .034, .042), (-.330, .150, .026, .030), (-.338, .095, .029, .032), (-.290, .048, .034, .026), (-.238, .030, .035, .019), (-.202, .022, .024, .014)],
    hoof=(.021, .050, .060), dew=.009,
    muscles=[(.225, .078, .820, .110, .036, .054, -50), (.240, .090, .680, .090, .036, .046, 78), (.270, .040, .775, .070, .040, .050, 60), (-.320, .066, .850, .100, .052, .062, -14), (-.240, .088, .690, .140, .044, .070, -62), (.0, .066, .800, .180, .054, .100, 2)],
    ridge=[(.130, .915, .120, .056, .040, -4)])
KINDS['langur'] = LANGUR
KINDS['oxteam'] = dict(KINDS['ox'], px=(470, 400, 215, 250), team='ox')


# ------------------------------------------------------------------ body
class Body:
    """The skin of one kind in its standing shape, with colours and the pull of every bone on every point; posed() bends it."""
    def __init__(self, S):
        self.S = S; F, H = S['fore'], S['hind']; self.P, self.up = {}, {}
        def bone(n, at, y=0, parent=None): self.P[n] = np.array((at[0], y, at[1]), float); self.up[n] = parent
        a, b, c = S['spine']; bone('mid', a); bone('chest', b, 0, 'mid'); bone('hips', c, 0, 'mid')
        for i, p in enumerate(S['neck']): bone('neck%d' % i, p, 0, 'chest' if i == 0 else 'neck%d' % (i - 1))
        bone('head', S['poll'], 0, 'neck2'); d = S['dock']; L = S['taill']; self.tail = S.get('tailn', 2); bone('tail0', d, 0, 'hips')
        if self.tail == 2: bone('tail1', (d[0] - L * .22, d[1] - L * .28), 0, 'tail0')
        else:
            for i in range(1, self.tail): bone('tail%d' % i, (d[0] - .045, d[1] - .02 - L * (0, .14, .38, .62)[i]), 0, 'tail%d' % (i - 1))
        if 'mouth' in S: fx, fz = S['face']; bone('jaw', (S['poll'][0] + fx * .10 + fz * .05, S['poll'][1] + fz * .10 - fx * .05), 0, 'head')
        for n in LEGS:
            q, y = (F, S['fy']) if n[0] == 'F' else (H, S['hy']); y *= 1 if n[1] == 'L' else -1
            for k in range(len(q) - 1): bone(n + str(k), q[k], y, ('chest' if n[0] == 'F' else 'hips') if k == 0 else n + str(k - 1))
        fx, fz = S['face']; self.HU, self.HN = Vector((fx, 0, fz)), Vector((-fz, 0, fx)); E = S['ear']
        for s, n in ((1, 'earL'), (-1, 'earR')): p = self.onhead(E['at'][0], E['at'][1], s * E['at'][2]); bone(n, (p.x, p.z), p.y, 'head')
        self.names = list(self.P); self.rest = {'F': np.array([lean(a, b) for a, b in zip(F, F[1:])]), 'R': np.array([lean(a, b) for a, b in zip(H, H[1:])])}
        self.long = {'F': np.array([math.dist(a, b) for a, b in zip(F, F[1:])]), 'R': np.array([math.dist(a, b) for a, b in zip(H, H[1:])])}
        self.v, self.f, self.c, self.W = np.zeros((0, 3)), [], np.zeros((0, 3)), np.zeros((0, len(self.names))); self.part = []
        self.skin(); self.extras()

    def onhead(self, s, f, y=0): p = self.S['poll']; return Vector((p[0], y, p[1])) + self.HU * s + self.HN * f

    def flesh(self):
        S = self.S; P = [solid(S['trunk'], seg=28), solid(S['throat'], seg=22)] + [solid(q, seg=16) for q in S.get('folds', ())]; hd = []; u = S['headlen'] / .354
        for s, a, b, w in S['skull']: c = self.onhead(s, (a + b) / 2); hd.append((c.x, c.z, w, (a - b) / 2))
        P.append(solid(hd, seg=20)); P += [lump(x, 0, z, a, b, c, t) for x, z, a, b, c, t in S['ridge']]; w, d, h = S['hoof']; r = S['dew']
        ey = S['eye']; ns = S['nostril']; toe = lambda q, x: q[-1][0] + x
        for y in (1, -1):
            for s, f, yy, r_ in ((.100, -.038, .028, .042), (ey[0] - .012, ey[1] + .018, .040, .020), (ns[0] - .012, ns[1] + .006, ns[2] * .8, .016)): r_ *= u; P.append(lump(*self.onhead(s, f, y * yy), r_, r_ * .75, r_))      # jowl, brow, nostril
            P += [lump(x, y * yy, z, a, b, c, t) for x, yy, z, a, b, c, t in S['muscles']]
            for leg, q, yy in ((S['foreleg'], S['fore'], S['fy']), (S['hindleg'], S['hind'], S['hy'])):
                P.append(solid(leg, y * yy, seg=14)); x, z = q[-1]
                if 'paw' in S: P += [lump(x + (.006 if abs(e) < 1 else -.014), y * yy + e * w * 1.25, .022, .036, .0155, .021, -8, 8) for e in (-1.15, -.4, .4, 1.15)] + [lump(x - .034, y * yy, .026, .034, .030, .024, 0, 8)]; continue
                for e in (1, -1): P.append(solid([(x - .026, h * 1.09375, w * .80, d * .62), (x - .016, h * .703125, w * .95, d * .80), (x - .004, .0, w * 1.15, d * 1.02)], y * yy + e * w * .92, seg=10, tilt=e * .004))      # cloven hoof
                fx, fz = q[-2]; P += [lump(fx - .030, y * yy + e * r * 1.2174, fz - .012, r * 1.3, r * .8, r, -60, 8) for e in (1, -1)]
        return P

    def add(self, v, f, c, W): n = len(self.v); self.v = np.vstack([self.v, v]); self.f += [tuple(i + n for i in q) for q in f]; self.c = np.vstack([self.c, c]); self.W = np.vstack([self.W, W])

    def skin(self):
        """Fuse the muscles into one smooth surface, then tie it to the bones."""
        S = self.S; v, f = [], []
        for a, b in self.flesh(): f += [tuple(i + len(v) for i in q) for q in b]; v += a
        o = mesh(v, f, mat('#808080')); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = S['vox']
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        f = [tuple(p.vertices) for p in e.polygons]; ed = np.empty(len(e.edges) * 2, int); e.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); bpy.data.objects.remove(o); deg = np.bincount(ed.ravel(), minlength=n)[:, None]
        def soft(x, k):
            for _ in range(k):
                s = np.zeros_like(x)
                for c in range(x.shape[1]): s[:, c] = np.bincount(ed[:, 0], x[ed[:, 1], c], n) + np.bincount(ed[:, 1], x[ed[:, 0], c], n)
                x = x * .4 + .6 * s / np.maximum(deg, 1)
            return x
        for hx, hy, hz, r, deep in S.get('hollows', ()): g = np.exp(-(((v[:, 0] - hx) ** 2 + (abs(v[:, 1]) - hy) ** 2 + (v[:, 2] - hz) ** 2) / r ** 2)); v[:, 1] -= np.sign(v[:, 1]) * g * deep; v[:, 2] -= g * deep * .5
        self.loose = np.zeros(n)
        if 'dewlap' in S:
            a, b = (np.array(q) for q in S['dewlap']); d = (b - a) / np.linalg.norm(b - a); out = (v[:, ::2] - a) @ np.array((d[1], -d[0])); along = (v[:, ::2] - a) @ d; self.loose = step(out, .0, .16) * step(abs(v[:, 1]), .062, .040) * step(along, -.12, -.02) * step(along, np.linalg.norm(b - a) + .02, np.linalg.norm(b - a) - .06); v[:, 1] += .010 * self.loose * np.sin(along * 36)
        if 'wool' in S:      # thick locks on the trunk, thinning out on neck and thighs
            m = step(v[:, 2], .50, .62) * step(v[:, 0], .46, .34) * step(v[:, 0] + .9 * (v[:, 2] - .9), .52, .36); nn = normals(v, f); g = np.array([pn.noise(Vector((p[0] * 21, p[1] * 21, p[2] * 24))) + .7 * pn.noise(Vector((p[0] * 40 + 4, p[1] * 40, p[2] * 44))) for p in v]); v = v + nn * (m * S['wool'] * (.75 + 1.5 * g))[:, None]
        self.v0 = v; v = soft(v, 3); big = soft(v, 34); nn = normals(v, f); hollow = soft(((big - v) * nn).sum(1)[:, None], 3)[:, 0]
        # every point first belongs to the nearest bone; then the borders are let flow into each other: narrow at the legs, wide on the trunk
        x, y, z = v.T; A = np.array(S['trunk']); D = np.full((n, len(self.names)), 9.); col = {k: i for i, k in enumerate(self.names)}
        def seg(a, b, r): a, b = np.array(a), np.array(b); t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(v - a - t[:, None] * (b - a), axis=1) / r
        xx = np.clip(x, A[1, 0], A[-2, 0]); tr = np.sqrt(((x - xx) / .07) ** 2 + (y / np.interp(xx, A[:, 0], A[:, 2])) ** 2 + ((z - np.interp(xx, A[:, 0], A[:, 1])) / np.interp(xx, A[:, 0], A[:, 3])) ** 2)
        for q, Y, R_, k0, par in ((S['fore'], S['fy'], S['fr'], 'F', 'chest'), (S['hind'], S['hy'], S['hr'], 'R', 'hips')):
            for s, side in ((1, 'L'), (-1, 'R')):
                for k in range(len(q) - 1): D[:, col[k0 + side + str(k)]] = seg((q[k][0], s * Y * 1.25, q[k][1]), (q[k + 1][0], s * Y, q[k + 1][1]), R_[k]) + 3 * (y * s < .006) + (0 if k > 1 else 1.2 * step(z, S['spine'][1][1] + .00, S['spine'][1][1] + .08))
        nk = [*S['neck'], S['poll']]; ax = np.array((nk[1][0] - nk[0][0], 0, nk[1][1] - nk[0][1])); ax /= np.linalg.norm(ax); on = (v - np.array((nk[0][0], 0, nk[0][1]))) @ ax
        for i in range(3): D[:, col['neck%d' % i]] = seg((nk[i][0], 0, nk[i][1]), (nk[i + 1][0], 0, nk[i + 1][1]), S.get('nr', (.105, .093, .081))[i]) + 2 * (on < -.01)
        p0, p1 = self.onhead(0, 0), self.onhead(S['headlen'], 0); D[:, col['head']] = seg(p0, p1, S.get('hr_', .070)) + 2 * ((v - np.array(p0)) @ np.array(self.HU) < -.018)
        trunk = [col['mid'], col['chest'], col['hips']]; D[:, trunk[0]] = tr; best = D.argmin(1); W = np.zeros_like(D); W[np.arange(n), best] = 1; c0, c1, h0, h1 = S['waist']; ch, hi = step(x, c0, c1), step(x, h0, h1); t = W[:, trunk[0]].copy(); W[:, trunk[0]], W[:, trunk[1]], W[:, trunk[2]] = t * (1 - ch - hi), t * ch, t * hi
        near, wide = soft(W, 7), soft(W, 70); knee = max(S['fore'][2][1], S['hind'][1][1]); k = step(z, knee - .10, knee + .02)[:, None]; W = near * (1 - k) + wide * k; W[W < .004] = 0; W /= W.sum(1)[:, None]
        if 'mouth' in S: s = (v - np.array(p0)) @ np.array(self.HU); fc = (v - np.array(p0)) @ np.array(self.HN); m = S['mouth']; q = W[:, col['head']] * step(fc, m[0] + .006, m[0] - .010) * step(s, m[1] - .10, m[1]); W[:, col['jaw']] = q; W[:, col['head']] -= q
        self.ed = ed; h = S['hind'][1]; self.flank = np.exp(-(((v[:, 0] - h[0] - .085) / .115) ** 2 + ((v[:, 2] - h[1] + .02) / .120) ** 2) ** 2); self.pull = W; self.nskin = n; self.fskin = f; self.add(v, f, PAINT[S['coat']](self, v, nn, hollow), W); self.furf = len(self.f)

    def rigid(self, v, f, c, bone, b2=None, t=None):
        """A part that hangs on one bone, or goes over from one to the next."""
        W = np.zeros((len(v), len(self.names))); W[:, self.names.index(bone)] = 1 if t is None else 1 - t
        if t is not None: W[:, self.names.index(b2)] = t
        self.add(np.array([tuple(p) for p in v]), f, np.array(c), W)

    def extras(self):
        S = self.S; E = S['ear']; look = COLOURS[S['coat']]
        for s, bone in ((1, 'earL'), (-1, 'earR')):        # leaf ears: hollow in front, pale hair inside
            p = self.onhead(E['at'][0], E['at'][1], s * E['at'][2]); t = E['to']; d = Vector((t[0], s * t[2], t[1])).normalized(); g = E.get('face', (.80, .30, -.25)); fwd = Vector((g[0], s * g[1], g[2])); fwd = (fwd - d * fwd.dot(d)).normalized(); w = d.cross(fwd); v, c = [], []; N, M = 9, 6
            for face in (0, 1):
                for i in range(N):
                    u = i / (N - 1); r = E['wide'] * (.42 + 2.1 * u - 2.05 * u * u - .44 * u ** 5) if u < 1 else .003
                    for j in range(M + 1):
                        g = (j / M * 2 - 1); a = g * (1.25 - .55 * u); q = p + d * (u * E['long'] - .012) + w * r * math.sin(a) / math.sin(1.25 - .55 * u) - fwd * r * .95 * (math.cos(a)) - Vector((0, 0, E.get('droop', .16))) * E['long'] * u * u * .6
                        q -= fwd * (.0075 * (1 - u * .6)) * face; v.append(q); edge = max(abs(g) ** 3, u ** 4)
                        c.append(look['earin'] * (1 - .45 * edge) if face == 0 else look['ear'] * (1 - .35 * u ** 3))
            f = []; n = N * (M + 1)
            for i in range(N - 1):
                for j in range(M): a = i * (M + 1) + j; f += [(a, a + 1, a + M + 2, a + M + 1), (n + a, n + a + M + 1, n + a + M + 2, n + a + 1)]
                for j in (0, M): a = i * (M + 1) + j; f.append((a, a + M + 1, n + a + M + 1, n + a))
            f += [((N - 1) * (M + 1) + j, (N - 1) * (M + 1) + j + 1, n + (N - 1) * (M + 1) + j + 1, n + (N - 1) * (M + 1) + j) for j in range(M)]; self.rigid(v, f, c, bone)
        x, z = S['dock']; L = S['taill']
        if self.tail > 2:       # a long whip with a brush of dark hair
            rn = random.Random(5); pts = [(.040, .010, .034, .026), (-.018, -.004, .030, .024), (-.045, -.05, .021, .019), (-.052, -.16, .0155, .0150), (-.052, -.32, .0125, .0125), (-.052, -.44, .0125, .0125), (-.054, -.50, .024, .022), (-.056, -.575, .031, .027), (-.055, -.64, .021, .019), (-.052, -.70, .004, .004)]
            q = spline([(x + a, z + b * L / .66, w, h) for a, b, w, h in pts], 4); v, f = solid([tuple(r) for r in q], sub=1, seg=12); v = np.array([tuple(p) for p in v]); down = (z - v[:, 2]) / L; b = step(down, .66, .72); g = np.arctan2(v[:, 1], v[:, 0] - x + .054)
            lock = 1 + b * .22 * np.sin(g * 4 + down * 9); v[:, 1] *= lock; v[:, 0] = x - .054 + (v[:, 0] - x + .054) * np.where(b > 0, lock, 1); c = look['tail'] + (look['brush'] - look['tail']) * b[:, None]; c = c * (1 + b * .35 * np.sin(g * 4 + down * 9))[:, None]
            W = np.zeros((len(v), len(self.names))); at = [0, .16, .40, .64]; e = [step(down, a - .06, a + .06) for a in at[1:]] + [np.zeros(len(v))]; t = np.ones(len(v))
            for i in range(4): W[:, self.names.index('tail%d' % i)] = t * (1 - e[i]); t = t * e[i]
            self.add(v, f, np.clip(c, 0, 1), W)
        elif 'bow' in S:
            k = S['bow']; a = -R(52); self.alt = []; sit = ((.0, .02, .034), (-.10, -.050, .032), (-.24, -.066, .027), (-.42, -.068, .024), (-.60, -.060, .022), (-.76, -.066, .022), (-.88, -.066, .010))
            sit = [(u * math.cos(a) - w * math.sin(a), u * math.sin(a) + w * math.cos(a), r) for u, w, r in sit]
            for pts in (((.05, -.03, .032), (-.045, .050, .031), (-.120, .220, .027), (-.115, .430, .024), (.000, .610, .022), (.170, .680, .021), (.330, .620, .022), (.420, .500, .023), (.445, .430, .008)), sit):
                q = spline([(x + b * k, z + c * k, r, r) for b, c, r in pts], 5); v, f = solid([tuple(t) for t in q], sub=1, seg=12); v = [tuple(p) for p in v]; n0 = len(self.v); far = [math.dist((p[0], p[2]), (x, z)) for p in v]; self.rigid(v, f, [look['tail'] * (1 - .30 * min(1, d / .8)) for d in far], 'hips', 'tail0', np.clip(np.array(far) / .10, 0, 1)); self.alt.append((n0, len(self.v)))
        elif 'curl' in S:      # carried in a ring over the back
            k = S['curl']; q = spline([(x + a * k, z + b * k, r, r) for a, b, r in ((.05, -.02, .034), (-.050, .030, .036), (-.105, .115, .040), (-.085, .215, .041), (.000, .265, .036), (.080, .235, .026), (.105, .170, .008))], 4); v, f = solid([tuple(t) for t in q], sub=1, seg=12); v = [tuple(p) for p in v]; self.rigid(v, f, [look['tail'] + (look['white'] - look['tail']) * .75 * float(step(p[0] + .5 * p[2], x + .5 * z + .05, x + .5 * z + .17)) for p in v], 'tail0')
        else: self.short_tail(look)
        if 'beard' in S:
            s, L, w = S['beard']; o = self.onhead(s, -.050); v, f = solid([(o.x + .010, o.z + .012, w, w * .9), (o.x + .004, o.z - L * .30, w * .85, w), (o.x - .012, o.z - L * .65, w * .55, w * .75), (o.x - .034, o.z - L, .004, .005)], seg=10); v = [tuple(p) for p in v]; self.rigid(v, f, [np.clip(look['face'] * (.80 + .35 * math.sin(6 * math.atan2(p[1], p[0] - o.x))), 0, 1) for p in v], 'head')
        self.hard = len(self.f); A = S.get('antler')
        if A: self.horns(A, look)
        self.gloss = len(self.f); e = S['eye']
        for s in (1, -1):
            v, f = lump(*self.onhead(e[0], e[1], s * (e[2] - e[3] * .55)), e[3] * 1.12, e[3], e[3] * .92, -35, 12); self.rigid(v, f, [C_('#140b07')] * len(v), 'head')

    def short_tail(self, look):
        S = self.S; x, z = S['dock']; L = S['taill']; q = spline([(x + .030, z + .004, .024, .020), (x - .016, z - .012, .026, .020), (x - L * .20, z - L * .26, .030, .020), (x - L * .27, z - L * .60, .029, .018), (x - L * .27, z - L * .88, .020, .012), (x - L * .26, z - L, .004, .003)], 4); v, f = solid([tuple(r) for r in q], sub=1, seg=12)      # tail: brown above, white below
        i = np.repeat(np.arange(len(q)), 12)[:len(v)]; u = i / (len(q) - 1); g = np.tile(np.sin(2 * np.pi * np.arange(12) / 12), len(q)); c = np.where((g < .25)[:, None], look['tail'] * (1 - .35 * u[:, None]), look['white']); self.rigid(v, f, c, 'tail0', 'tail1', step(u, .18, .50))

    def horns(self, A, look):
        for s in (1, -1):
            o = self.onhead(A['at'][0], A['at'][1] - .010, s * A['at'][2]); at = lambda p: o + Vector((p[0], s * p[1], p[2])) * A['size']
            for pts, th in [(A['beam'], A['thick'])] + A['tines']:
                q = spline([(*at(p), r) for p, r in zip(pts, th)], 6); v, c = [], []; n = len(q); rn = random.Random(3)
                for i, p in enumerate(q):
                    dr = Vector(q[min(i + 1, n - 1)][:3]) - Vector(q[max(i - 1, 0)][:3]); m = dr.to_track_quat('Z', 'Y').to_matrix(); u = i / (n - 1)
                    for k in range(8): g = 2 * math.pi * k / 8; rr = p[3] * (1 + (.10 * math.sin(k * 2.4 + i * .5)) * (1 - u)); v.append(Vector(p[:3]) + m @ Vector((rr * math.cos(g), rr * math.sin(g), 0))); c.append(look['horn'] * (1 - .30 * (k % 2)) * (1 - u ** 2.5) * (.80 + .3 * u) + look['tip'] * u ** 2.5)
                self.rigid(v, [(i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k) for i in range(n - 1) for k in range(8)] + [tuple(range(n * 8 - 8, n * 8))], c, 'head')
            r = A.get('burr', 1); v, f = lump(*(at((.0, 0, .004))), .034 * r, .034 * r, .017 * r, 0, 10); self.rigid(v, f, [look['horn'] * .8] * len(v), 'head')      # the burr

    # -------------------------------------------------------------- bending
    def matrices(self, turn, root):
        """turn: bone -> (about x, about y, about z, shift). Returns the movement of every bone from the standing shape."""
        M = {}
        for n in self.names:
            x, y, z, sh = turn.get(n, (0, 0, 0, None)); r = np.array(Euler((R(x), R(-y), R(z))).to_matrix()); p = self.P[n]; m = np.eye(4); m[:3, :3] = r; m[:3, 3] = p - r @ p + (0 if sh is None else np.array(sh)); M[n] = (root if self.up[n] is None else M[self.up[n]]) @ m
        return M

    def sway(self, turn):
        x, y = turn['_sway']; o = np.zeros_like(self.v); k = self.loose; o[:self.nskin, 0], o[:self.nskin, 1] = k * x, k * y; return o

    def posed(self, turn, root):
        """Points of the bent skin. The bones' turns are blended as turns (dual quaternions), so joints keep their thickness."""
        M = self.matrices(turn, root); Q = []; ref = None
        for n in self.names:
            m = M[n]; q = np.array(Matrix(m[:3, :3].tolist()).to_quaternion()); par = self.up[n]
            if par is not None and q @ Q[self.names.index(par)][0] < 0: q = -q
            t = m[:3, 3]; w, x, y, z = q; d = .5 * np.array((-t[0] * x - t[1] * y - t[2] * z, t[0] * w + t[1] * z - t[2] * y, -t[0] * z + t[1] * w + t[2] * x, t[0] * y - t[1] * x + t[2] * w)); Q.append((q, d))
        A = self.W @ np.array([q for q, _ in Q]); B = self.W @ np.array([d for _, d in Q]); l = np.linalg.norm(A, axis=1)[:, None]; A /= l; B /= l; w, u = A[:, :1], A[:, 1:]; e, h = B[:, :1], B[:, 1:]; v = self.v; self.turned = w, u
        return v + 2 * np.cross(u, np.cross(u, v) + w * v) + 2 * (w * h - e * u + np.cross(u, h)) + (self.sway(turn) if '_sway' in turn else 0), M


def ground(B, v, limp=0):
    """Set it down on the ground; a loose dewlap does not carry it, but spreads where it touches."""
    k = np.zeros(len(v)); k[:B.nskin] = B.loose
    for a, b in getattr(B, 'alt', ()): k[a:b] = 1      # the langur's tail lies along the ground
    low = v[k < .3, 2].min(); v = v - (0, 0, low if limp or low < 0 else 0); d = np.maximum(0, .012 - v[:, 2]) * (k > 0); v[:, 2] += d * .97; broad = np.ones(len(v))
    for i, j in getattr(B, 'alt', ()): broad[i:j] = 0
    v[:, 1] += d * .5 * np.sign(v[:, 1] + 1e-6) * broad; return v


def eased(B, v, k=24, whole=0):
    """The skin of the flank slides over the thigh instead of folding into a dark pocket: smoothed there after bending."""
    if B.S.get('mush') and not whole:      # lying down the thigh is folded up and must keep its fullness
        far = max(abs(math.degrees(2 * math.asin(B.turned[1][:B.nskin][B.W[:B.nskin, B.names.index(n_)] > .8][:, 1].mean()))) for n_ in ('RL0', 'RR0')); t = min(1, max(0, (far - 30) / 10)); return mushed(B, v) if t == 0 else eased(B, v, k, 1) * t + (mushed(B, v) * (1 - t) if t < 1 else 0)
    n = B.nskin; w = np.where(B.flank > .02, B.flank, 0); on = np.flatnonzero(w); at = np.full(n, -1); at[on] = np.arange(len(on)); e = B.ed[(w[B.ed] > 0).all(1)]; a, b = at[e[:, 0]], at[e[:, 1]]; m = len(on); x = v[on].copy(); deg = np.maximum(np.bincount(np.r_[a, b], minlength=m), 1)[:, None]; g = .6 * w[on][:, None]
    for _ in range(k): x += g * (np.stack([np.bincount(a, x[b, c], m) + np.bincount(b, x[a, c], m) for c in range(3)], 1) / deg - x)
    v = v.copy(); v[on] = x; return v


def mushed(B, v, k=420):
    """Buttock, thigh and flank of cattle: the bent skin is made wholly smooth there, then the shape it has at rest is laid back on, turned with the leg. So neither a step
    under the tail nor a hole before the thigh can arise, and standing still nothing changes."""
    n = B.nskin
    if not hasattr(B, 'mush'):
        x, y, z = B.v[:n].T; w = step(x, .00, -.12) * step(z, .34, .46) * step(z, .97, .86); on = np.flatnonzero(w > .01); at = np.full(n, -1); at[on] = np.arange(len(on)); e = B.ed[(w[B.ed] > .01).all(1)]; a, b = at[e[:, 0]], at[e[:, 1]]; B.mush = on, np.r_[a, b], np.r_[b, a], .6 * w[on][:, None]
    on, a, b, g = B.mush; m = len(on); deg = np.maximum(np.bincount(a, minlength=m), 1)[:, None]
    def film(x):
        x = x.copy()
        for _ in range(k): x += g * (np.stack([np.bincount(a, x[b, c], m) for c in range(3)], 1) / deg - x)
        return x
    if not hasattr(B, 'form'): r = B.v[on]; B.form = r - film(r)
    d = B.form; r = B.v[on]
    for n_, side in (('RL0', 1), ('RR0', -1)):      # with the leg drawn back the buttock is stretched flat
        q = B.turned[1][:n][B.W[:n, B.names.index(n_)] > .8]; back = np.clip(math.degrees(2 * math.asin(q[:, 1].mean())) / 11, 0, 1); d = d * (1 - back * step(r[:, 1] * side, -.03, .02) * step(r[:, 0], -.24, -.36) * step(r[:, 2], .50, .60))[:, None]
    w, u = (q[on] for q in B.turned); v = v.copy(); v[on] = film(v[on]) + d + 2 * np.cross(u, np.cross(u, d) + w * d); return v


def tailed(B, v, p):
    """Of the langur's two tails, raised and lying, only the one that fits the posture is kept."""
    if hasattr(B, 'alt'): a, b = B.alt[0 if p.get('seated') else 1]; v = v.copy(); v[a:b] = v[a:b].mean(0) * 0 + v[:B.nskin].mean(0)
    return v


def normals(v, f):
    q = np.array([(a[0], a[1], a[2]) for a in f]); fn = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); nn = np.zeros_like(v)
    for k in range(3): np.add.at(nn, q[:, k], fn)
    return nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]


# ------------------------------------------------------------------ coats, painted on the standing skin so that the pattern moves with it
COLOURS = {'chital': dict(coat=C_('#6d3d22'), lite=C_('#8c5d36'), dark=C_('#2b1910'), neck=C_('#4a3224'), face=C_('#654b34'), white=C_('#d6cab4'), sock=C_('#826243'), black=C_('#21140d'), earin=C_('#d9c3a4'), ear=C_('#7d5230'), tail=C_('#7a4420'), horn=C_('#745a3e'), tip=C_('#d2c19c')),
    'grey': dict(coat=C_('#756d62'), lite=C_('#978e80'), dark=C_('#37322d'), shade=.66, face=C_('#665e54'), nose=C_('#171210'), ring=C_('#b0a695'), leg=C_('#80776a'), skin=C_('#7d6256')),
    'white': dict(coat=C_('#968e81'), lite=C_('#b3ab9d'), dark=C_('#322d28'), shade=.72, face=C_('#8b8377'), nose=C_('#171210'), ring=C_('#bdb4a5'), leg=C_('#9c9486'), skin=C_('#8a7063')),
    'red': dict(coat=C_('#5c301c'), lite=C_('#7c4b2e'), dark=C_('#2a160e'), shade=.55, face=C_('#532b1a'), nose=C_('#241511'), ring=C_('#b98a62'), leg=C_('#66381f'), skin=C_('#8c5f4c')),
    'pied': dict(coat=C_('#979080'), lite=C_('#aaa292'), dark=C_('#8b8172'), shade=.35, face=C_('#4d2817'), nose=C_('#1d1411'), ring=C_('#b7ad9b'), leg=C_('#958d7e'), skin=C_('#94705f'), patch=C_('#522a17'))}
COLOURS['hind'] = dict(COLOURS['chital'], coat=C_('#74442a'), lite=C_('#96673f'), dark=C_('#3a2215'), neck=C_('#6d4329'), face=C_('#6c4e35'), tail=C_('#7f4a28'))
COLOURS['black'] = dict(coat=C_('#403b38'), lite=C_('#5d5650'), dark=C_('#1d1918'), shade=.45, face=C_('#36312e'), nose=C_('#141110'), ring=C_('#5a524b'), leg=C_('#3c3734'), skin=C_('#3c3432'))
for k_ in ('grey', 'white', 'red', 'pied', 'black'): q = COLOURS[k_]; q.update(tail=q['coat'] * .92, brush=C_('#1a1411'), ear=q['face'] * 1.15, earin=C_('#c49a86'), horn=C_('#6a6052'), tip=C_('#231c17'))
COLOURS['black']['earin'] = C_('#5e4c44')


def paint_chital(B, v, nn, hollow):
    """Rufous, darker along the back; white spots in loose rows; white throat, belly, inner legs and rump; a dark band over the muzzle."""
    S, K = B.S, COLOURS[B.S['coat']]; x, y, z = v.T; n = len(v); C = np.repeat(K['coat'][None], n, 0); mix = lambda t, c: C + (np.asarray(c) - C) * np.clip(t, 0, 1)[:, None]; A = np.array(S['trunk']); xx = np.clip(x, A[0, 0], A[-1, 0])
    zc, hw, hd = (np.interp(xx, A[:, 0], A[:, k]) for k in (1, 2, 3)); up = (z - zc) / hd; legs = step(z, .66, .58)
    s = (v - np.array(B.onhead(0, 0))) @ np.array(B.HU); f = (v - np.array(B.onhead(0, 0))) @ np.array(B.HN); a, b = np.array(S['neck'][0]), np.array(S['poll']); ax = (b - a) / np.linalg.norm(b - a); along = (v[:, ::2] - a) @ ax; across = (v[:, ::2] - a) @ np.array((-ax[1], ax[0]))      # up the neck; behind it
    head = step(s, -.03, .01) * step(z, .98, 1.02); neck = step(along, -.02, .14) * (1 - head) * step(z, .80, .90) * step(x, .20, .28); trunk = (1 - head) * (1 - neck) * (1 - legs)
    hair = np.array([pn.noise(Vector((p[0] * 26, p[1] * 60, p[2] * 60 + p[0] * 30))) + .6 * pn.noise(Vector((p[0] * 60, p[1] * 120, p[2] * 120))) for p in v]); cloud = np.array([pn.noise(Vector(p) * 7) for p in v])
    C = mix(trunk * step(up, .20, .95) * .74, K['dark']); C = mix(trunk * step(up, .25, -.55) * .55, K['lite']); C = mix(.18 * cloud + .10, K['lite'])
    C = mix(neck * (.72 + .15 * cloud), K['neck']); C = mix(neck * step(across, .02, .09) * .55, K['dark']); C = mix(head * .85, K['face'])
    spine_ = trunk * step(abs(y), .030, .010) * step(up, .6, .85); C = mix(spine_ * .85, K['dark'] * .62)
    # legs: paler towards the hooves, a brown line down the front
    C = mix(legs * step(z, .56, .34) * .72, K['sock']); front = step(nn[:, 0], .35, .85); C = mix(step(z, .46, .36) * front * .45, K['dark'])
    # white: belly, inside of the legs, buttocks round the tail, throat, chin, lips
    jag = .10 * hair; C = mix(trunk * step(up + jag, -.66, -.84) * step(x, .30, .20) * step(-nn[:, 2], .05, .45), K['white']); inner = np.where(y > 0, -nn[:, 1], nn[:, 1]); C = mix(legs * step(z, .24, .40) * step(inner + .3 * jag, .10, .60) * .92, K['white'])
    rump = step(np.hypot((z - .815) / 1.25, y * 1.0) + .05 * hair, .105, .082) * step(x, -.400, -.440) * step(z, .60, .68); C = mix(rump, K['white']); C = mix(step(np.hypot((z - .815) / 1.25, y) , .078, .100) * step(np.hypot((z - .815) / 1.25, y), .130, .108) * step(x, -.400, -.440) * step(z, .72, .80) * .5, K['dark'])
    C = mix(neck * step(along, .20, .27) * step(across + .02 * hair, -.028, -.052), K['white']); C = mix(head * step(f + .010 * hair, -.028, -.046) * step(s, .02, .06), K['white'])      # throat patch, lower jaw
    m0 = S['headlen']; C = mix(head * step(s, m0 - .125, m0 - .105) * step(s, m0 - .052, m0 - .072) * step(f, -.022, .0) * .85, K['black'] * 1.6); C = mix(head * step(s, m0 - .058, m0 - .045) * step(s, m0 - .022, m0 - .034) * .55, K['white']); C = mix(head * step(f, .028, .046) * step(s, .11, .02) * .55, K['dark'])      # band, pale muzzle, dark brow
    C = mix(head * step(s, m0 - .040, m0 - .028) * step(f, -.020, -.006), K['black'])                      # wet nose
    e = np.array(B.onhead(*S['eye'][:2], 0)); q = np.linalg.norm(np.c_[x - e[0], z - e[2]], axis=1); C = mix(head * step(q, .038, .026) * step(abs(y), .025, .035) * .42, K['white'])      # pale ring round the eye
    # spots: rows that run with the back, uneven in place and size, the lowest one closing to a broken line
    rn = random.Random(11); kd = KDTree(n)
    for i, p in enumerate(v): kd.insert(p, i)
    kd.balance(); from mathutils.bvhtree import BVHTree; tree = BVHTree.FromPolygons([tuple(p) for p in v], B.fskin); spots = []
    for side in (1, -1):
        for r, g in enumerate((76, 57, 37, 15, -8, -31, -50)):
            t = -.460 + rn.random() * .08
            while t < .335:
                j = (g + 4 * math.sin(t * 9 + r * 2.1) + rn.uniform(-7, 7)) * (1 - .10 * (t > .15)); ang = R(j); c = np.interp(t, A[:, 0], A[:, 1]); h = tree.ray_cast(Vector((t, side * .5 * math.cos(ang), c + .5 * math.sin(ang) * 1.3)), Vector((0, -side * math.cos(ang), -math.sin(ang) * 1.3)).normalized())[0]
                big = (.0145, .0150, .0150, .0145, .0130, .0115, .0105)[r] * rn.uniform(.62, 1.20)
                if h and not (t > .30 and r < 2) and rn.random() > .10: spots.append((h, big, rn.uniform(-.25, .25), 1.5 if r == 6 else 1.15))
                t += (.056 if r == 6 else .090) * rn.uniform(.66, 1.42)
    w = np.zeros(n)
    for h, big, tilt, long_ in spots:
        for p, i, d in kd.find_range(h, big * 2): dx = p.x - h.x; dl = math.sqrt(max(0, d * d - dx * dx)); dz = dl * (1 if p.z > h.z else -1) + dx * tilt; w[i] = max(w[i], float(step(math.hypot(dx / long_, dz) + .003 * hair[i], big * 1.12, big * .74)))
    C = mix(w * (1 - head) * step(up, -.92, -.80) * (1 - rump) * np.where(up > .9, .7, .90) * (.38 + .62 * step(up, -.72, .05)), K['white'])
    C *= (1 + .13 * hair * (1 - .5 * w))[:, None]; C *= np.clip(1 - hollow * 130, .38, 1.40)[:, None]          # hair; shade between the muscles
    hoof = step(z, .062, .054); C = mix(hoof, K['black']); return np.clip(C, 0, 1)


COLOURS.update(goat_black=dict(coat=C_('#2b2522'), lite=C_('#4a3e36'), dark=C_('#141010'), neck=C_('#2b2522'), face=C_('#2e2723'), leg=C_('#3a302a'), nose=C_('#15100e'), white=C_('#b9ad98'), patch=(.24, 11.3), blaze=1, earin=C_('#8a6f60')),
    goat_brown=dict(coat=C_('#4c392c'), lite=C_('#735c48'), dark=C_('#231914'), neck=C_('#453226'), face=C_('#4e382a'), leg=C_('#3a2418'), nose=C_('#241610'), white=C_('#b89a78'), stripe=1, cheek=1, earin=C_('#b98d74')),
    goat_white=dict(coat=C_('#b3a78f'), lite=C_('#c6bca6'), dark=C_('#8d7f69'), neck=C_('#483527'), face=C_('#483527'), leg=C_('#b0a48c'), nose=C_('#3a241c'), white=C_('#c2b7a0'), patch=(.22, 9.6), tan=C_('#473426'), blaze=1, earin=C_('#c0937c')),
    wool_pale=dict(coat=C_('#a8977a'), lite=C_('#bfb092'), dark=C_('#75654e'), neck=C_('#9c8a6c'), face=C_('#33251d'), leg=C_('#6a5340'), nose=C_('#17100d'), white=C_('#bfb092'), earin=C_('#a07a68')),
    wool_dark=dict(coat=C_('#5c4638'), lite=C_('#806450'), dark=C_('#1f1512'), neck=C_('#38281f'), face=C_('#2a1d18'), leg=C_('#33251e'), nose=C_('#120c0a'), white=C_('#8a7058'), earin=C_('#7c5a4c')))
for k_ in ('goat_black', 'goat_brown', 'goat_white', 'wool_pale', 'wool_dark'): q = COLOURS[k_]; q.update(tail=q['coat'] * .95, ear=q['face'] * 1.12, horn=C_('#5d5146') if k_[0] == 'g' else C_('#9a8867'), tip=C_('#2a231e'))


COLOURS.update(buck=dict(coat=C_('#32241c'), lite=C_('#4d382a'), dark=C_('#17110e'), neck=C_('#241a15'), face=C_('#1f1713'), leg=C_('#33251d'), nose=C_('#0f0b09'), white=C_('#c9beaa'), rings=1, earin=C_('#9d8878'), horn=C_('#5a4d40'), tip=C_('#241c17')),
    doe=dict(coat=C_('#7a5838'), lite=C_('#987552'), dark=C_('#523825'), neck=C_('#775537'), face=C_('#735237'), leg=C_('#9a7248'), nose=C_('#1a120e'), white=C_('#cec3af'), rings=1, earin=C_('#c0a78f'), horn=C_('#5a4d40'), tip=C_('#241c17')),
    dog=dict(coat=C_('#5d4834'), lite=C_('#87725a'), dark=C_('#3c2d20'), neck=C_('#584430'), face=C_('#523e2d'), leg=C_('#6c5843'), nose=C_('#100c0a'), white=C_('#c8b18c'), dog=1, earin=C_('#a07a60'), horn=C_('#5a4d40'), tip=C_('#241c17')))
COLOURS['langur'] = dict(coat=C_('#85785f'), lite=C_('#a99c81'), dark=C_('#5c5140'), neck=C_('#978a70'), face=C_('#a3967c'), leg=C_('#7d7059'), nose=C_('#14100e'), white=C_('#bdb196'), monkey=1, earin=C_('#241c18'), horn=C_('#5a4d40'), tip=C_('#241c17'))
for k_ in ('buck', 'doe', 'dog', 'langur'): q = COLOURS[k_]; q.update(tail=q['coat'] * .95, ear=q['face'] * 1.12)


def paint_small(B, v, nn, hollow):
    """Goats and sheep. Head, neck and legs are found by the bones they hang on, so that any proportions will do."""
    S, K = B.S, COLOURS[B.S['coat']]; x, y, z = v.T; n = len(v); C = np.repeat(K['coat'][None], n, 0); mix = lambda t, c: C + (np.asarray(c) - C) * np.clip(t, 0, 1)[:, None]; col = {k: i for i, k in enumerate(B.names)}; A = np.array(S['trunk']); xx = np.clip(x, A[0, 0], A[-1, 0])
    zc, hd = (np.interp(xx, A[:, 0], A[:, k]) for k in (1, 3)); up = (z - zc) / hd; head = np.clip(B.pull[:, col['head']] + (B.pull[:, col['jaw']] if 'jaw' in col else 0), 0, 1); neck = np.clip(sum(B.pull[:, col['neck%d' % i]] for i in range(3)), 0, 1); legs = step(z, .62, .52) * (1 - head)
    p0 = np.array(B.onhead(0, 0)); s = (v - p0) @ np.array(B.HU); f = (v - p0) @ np.array(B.HN); m0 = S['headlen']; trunk = (1 - head) * (1 - neck) * (1 - legs); wool = 'wool' in S
    hair = np.array([pn.noise(Vector((p[0] * 24, p[1] * 60, p[2] * 40 + p[0] * 24))) + .6 * pn.noise(Vector((p[0] * 55, p[1] * 120, p[2] * 100))) for p in v]); cloud = np.array([pn.noise(Vector(p) * 6) for p in v])
    C = mix(trunk * step(up, -.10, -.80) * .60, K['lite']); C = mix(trunk * step(up, .35, 1.0) * (.25 if wool else .40), K['dark'] if not wool else K['lite']); C = mix(.20 * cloud + .08, K['lite']); C = mix(neck * (.85 + .1 * cloud), K['neck']); C = mix(legs * .85, K['leg']); C = mix(step(z, .30, .10) * .30, K['dark'])
    if 'patch' in K:        # clouds of the other colour with torn edges
        t, seed = K['patch']; q = np.array([pn.noise(Vector((p[0] * 3.4 + seed, (p[1] + .4) * 2.7, p[2] * 3.2 + seed * .7))) + (.75 if 'tan' in K else .38) * pn.noise(Vector((p[0] * 8 + seed, p[1] * 7, p[2] * 8))) for p in v]) + .05 * hair; w = step(q, t - .02, t + .02) * (1 - head) * (1 - neck * ('tan' in K)); C = mix(w * .95, K.get('tan', K['white']))
    if 'stripe' in K: C = mix((trunk + neck) * step(abs(y), .034, .014) * step(nn[:, 2], .2, .6) * .85, K['dark'])
    inner = np.where(y > 0, -nn[:, 1], nn[:, 1])
    if 'rings' in K:        # the white below, cut off sharply from the dark flank; inside of the legs, rump
        under = np.clip(step(-nn[:, 2], .15, .60) + step(inner, .1, .4), 0, 1); C = mix(trunk * step(up + .05 * hair + .10 * (x - .1), -.34, -.42) * np.where((x < -.17) | (x > .22), under, 1), K['white']); C = mix(np.clip(legs + step(z, .74, .66) * (1 - neck) * (1 - head), 0, 1) * step(inner, .15, .50) * .95, K['white']); C = mix(step(np.hypot((z - .80) / 1.3, y), .100, .080) * step(x, -.395, -.440) * .95, K['white']); C = mix(neck * step(z, .84, .78) * step(-nn[:, 2] + nn[:, 0], .5, .9) * .9, K['white'])
    if 'dog' in K: C = mix(trunk * step(up, -.45, -.85) * step(-nn[:, 2], .0, .55) * step(x, -.34, -.22) * .75, K['white']); C = mix((neck + trunk * step(x, .25, .33)) * step(nn[:, 0] - nn[:, 2], .6, 1.1) * .65, K['white']); C = mix(step(z, .24, .08) * .75, K['white']); C = mix(trunk * step(up, .55, .95) * .35, K['dark'])
    C = mix(head, K['face'])
    if 'rings' in K: q = np.hypot(s - S['eye'][0], f - S['eye'][1]); C = mix(head * step(q, .037, .029) * step(abs(y), .026, .036) * .80, K['white']); C = mix(head * step(f + .06 * s, -.030, -.040) * step(s, .02, .05), K['white']); C = mix(head * step(s, m0 - .050, m0 - .036) * step(f, -.030, -.018) * .8, K['white'] * .8)
    if 'monkey' in K:       # black face in a pale ruff, black hands and feet, pale breast
        C = mix(head * step(s, .02, .075) * .6, K['white']); C = mix(head * step(s + .35 * f, .082, .098) * step(f, .062, .050), K['nose'] * 1.25); C = mix(step(z, .19, .10), K['nose'] * 1.3); C = mix(trunk * step(nn[:, 0] - nn[:, 2], .5, 1.1) * .5, K['white'])
    if 'dog' in K: C = mix(head * step(f + .20 * (s - .10), -.022, -.045) * .7, K['white']); C = mix(head * step(s, m0 - .16, m0 - .05) * step(f, -.05, -.01) * .45, K['dark'])
    if 'blaze' in K: C = mix(head * step(abs(y) + .005 * hair, .026, .014) * step(f, .0, .02) * step(s, -.01, .02) * .9, K['white'])
    e = np.array(S['eye'][:2])
    if 'cheek' in K:        # pale stripes from the eyes to the muzzle, pale lips
        C = mix(head * step(abs(f - e[1] + .012 + (s - e[0]) * .10), .013, .006) * step(abs(s - .16), .10, .08) * step(abs(y), .020, .028) * .85, K['white'])
    C = mix(head * step(s, m0 - .075, m0 - .045) * (.40 if not ('rings' in K or 'dog' in K or 'monkey' in K) else 0), K['white'] if K['coat'].sum() > .05 and not wool else K['lite']); C = mix(head * step(s + .3 * abs(f), m0 - .034, m0 - .020), K['nose']); C = mix(head * step(abs(f + .034), .0075, .003) * step(s, m0 - .115, m0 - .085) * .75, K['nose'])      # lips, nose, line of the mouth
    q = np.hypot(s - e[0], f - e[1]); C = mix(head * step(q, *((.026, .019) if 'rings' in K else (.036, .022))) * step(abs(y), .030, .042) * .65, K['nose'])
    C *= (1 + (.20 if not wool else .10) * hair)[:, None]; C *= np.clip(1 - hollow * (50 if wool else 100), .45, 1.32)[:, None]; C = mix(step(z, .064, .056) if 'paw' not in S else step(z, .016, .010) * .6, K['nose'] * 1.2); return np.clip(C, 0, 1)


def paint_cattle(B, v, nn, hollow):
    """Grey, white, red or pied: darker over neck, hump and quarters, pale below; black muzzle with a pale ring above it; wrinkles down the neck and the dewlap."""
    S, K = B.S, COLOURS[B.S['coat']]; x, y, z = v.T; n = len(v); C = np.repeat(K['coat'][None], n, 0); mix = lambda t, c: C + (np.asarray(c) - C) * np.clip(t, 0, 1)[:, None]; A = np.array(S['trunk']); xx = np.clip(x, A[0, 0], A[-1, 0])
    zc, hd = (np.interp(xx, A[:, 0], A[:, k]) for k in (1, 3)); up = (z - zc) / hd; legs = step(z, .60, .50) * (1 - step(abs(y), .05, .02) * step(z, .40, .45)); p0 = np.array(B.onhead(0, 0)); s = (v - p0) @ np.array(B.HU); f = (v - p0) @ np.array(B.HN)
    a, b = np.array(S['neck'][0]), np.array(S['poll']); ax = (b - a) / np.linalg.norm(b - a); along = (v[:, ::2] - a) @ ax; across = (v[:, ::2] - a) @ np.array((-ax[1], ax[0])); head = step(s, -.03, .02) * step(f, -.140, -.122) * step(x, .55, .59) * step(abs(y), .15, .13); neck = step(along, -.04, .16) * (1 - head) * step(z, .56, .74) * step(x, .14, .42)
    hair = np.array([pn.noise(Vector((p[0] * 22, p[1] * 50, p[2] * 50 + p[0] * 26))) + .6 * pn.noise(Vector((p[0] * 50, p[1] * 100, p[2] * 100))) for p in v]); cloud = np.array([pn.noise(Vector(p) * 5) for p in v]); trunk = (1 - head) * (1 - neck) * (1 - legs)
    C = mix(trunk * step(up, .10, -.75) * .75, K['lite']); C = mix(.16 * cloud + .06, K['lite'])
    if 'patch' in K:      # large clouds of colour with ragged edges; the head whole, with a blaze
        q = np.array([pn.noise(Vector((p[0] * 3.1 + 5.3, (p[1] + .4) * 2.6, p[2] * 3.0 + 2.1))) for p in v]) + .05 * hair; pat = np.maximum(step(q, .06, .10), step(along, .19, .23)) * (1 - legs * .8); C = mix(pat * (1 - head), K['patch'])
    sh = K['shade']; hump = step(np.hypot((x - .13) / .24, (z - 1.10) / .19), 1.15, .60); quarter = step(np.hypot((x + .43) / .20, (z - .78) / .26), 1.15, .45); fore_ = step(np.hypot((x - .31) / .17, (z - .74) / .24), 1.2, .5)
    dew = step(B.loose, .10, .55) * (1 - head)
    C = mix(sh * np.clip(neck * (.80 + .3 * cloud) * (1 - .6 * dew) + hump * B.S.get('high', 1.) + quarter * (.42 + .4 * cloud) + fore_ * (.34 + .4 * cloud), 0, .95), K['dark']); C = mix(trunk * step(up, .82, 1.0) * step(abs(y), .06, .02) * .35 * sh / .6, K['dark'])
    C = mix(legs * .8, K['leg']); inner = np.where(y > 0, -nn[:, 1], nn[:, 1]); C = mix(legs * step(inner, .2, .8) * .55, K['lite'])
    knee = step(abs(z - S['fore'][3][1]), .055, .020) * step(x, .1, .15) * step(nn[:, 0], 0., .6); C = mix(knee * .45, K['dark']); C = mix(step(z, .150, .105) * .55, K['dark'])      # knees, pasterns
    # wrinkles that run down the neck, folds of the dewlap
    wr = neck * step(np.sin(along * 95 + 5 * cloud), .45, .95); C *= (1 - .20 * wr)[:, None]; C = mix(dew * .22, K['lite']); C *= (1 - .10 * dew * step(np.sin(x * 60 + z * 74), .3, .9))[:, None]
    C = mix(head * .85, K['face']); m0 = S['headlen']; C = mix(head * step(f, -.02, -.075) * step(s, .26, .16) * .6, K['lite']); C = mix(head * step(s, m0 - .125, m0 - .085) * .85, K['ring']); C = mix(head * step(s + .4 * abs(f), m0 - .066, m0 - .050), K['nose'])
    if 'patch' in K: C = mix(head * step(abs(y) + .004 * hair, .034, .020) * step(f, -.005, .02) * step(s, m0 - .06, m0 - .08), K['lite'])
    m = S['mouth']; C = mix(head * step(abs(f - m[0]), .0095, .004) * step(s, m[1] + .02, m[1] + .06) * .8, K['nose'])                                                                                          # the line of the mouth
    e = np.array(B.onhead(*S['eye'][:2], 0)); q = np.linalg.norm(np.c_[x - e[0], z - e[2]], axis=1); C = mix(head * step(q, .046, .028) * step(abs(y), .035, .05) * .72, K['nose'] * 1.6)      # dark rims of the eyes
    if S['coat'] != 'white': C = mix(step(np.hypot(np.hypot((x + .25) / .11, y / .10), (z - .475) / .085), 1.05, .8) * step(z, .62, .56) * .8, K['skin'])                                                               # udder
    C *= (1 + .10 * hair)[:, None]; C *= np.clip(1 - hollow * 85, .42, 1.30)[:, None]; C = mix(step(z, S['hoof'][2] - .002, S['hoof'][2] - .010), K['nose'] * 1.3); return np.clip(C, 0, 1)


PAINT = {**dict.fromkeys(('goat_black', 'goat_brown', 'goat_white', 'wool_pale', 'wool_dark', 'buck', 'doe', 'dog', 'langur'), paint_small), 'chital': paint_chital, 'hind': paint_chital, **dict.fromkeys(('grey', 'white', 'red', 'pied', 'black'), paint_cattle)}



# ------------------------------------------------------------------ in Blender
class Beast:
    """The body as Blender meshes: hide, horn, eyes."""
    def __init__(self, name):
        self.S = KINDS[name]; self.B = B = Body(self.S); self.root = joint(); self.parts = []; gl = lambda o, v: setattr(next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'], 'default_value', v)
        for a, b, look, shine in ((0, B.furf, ('#ffffff', .62, 0., .10, 14), .14), (B.furf, B.hard, ('#ffffff', .85), .1), (B.hard, B.gloss, ('#ffffff', .55), .35), (B.gloss, len(B.f), ('#ffffff', .16), .8)):
            if b <= a: continue
            f = B.f[a:b]; lo, hi = min(min(q) for q in f), max(max(q) for q in f) + 1; o = mesh(B.v[lo:hi], [tuple(i - lo for i in q) for q in f], mat(*look, vcol=True), self.root, cols=B.c[lo:hi]); gl(o, shine); self.parts.append((o, lo, hi))

    def pose(self, p, d, scale):
        T, M, _ = moves_beasts.solve(self.B, p); v, _ = self.B.posed(T, M); v = ground(self.B, tailed(self.B, eased(self.B, v), p), p.get('limp')) - (0, 0, self.S.get('sunk', 0))
        self.shape = v
        for o, a, b in self.parts: o.data.vertices.foreach_set('co', v[a:b].ravel()); o.data.update()
        self.root.rotation_euler = (0, 0, R(45 * d)); self.root.scale = (scale,) * 3; bpy.context.view_layer.update()


def yoke(parent, gap, back=-1.05, low=.62):
    """The wooden beam over two necks, its pins, and the pole that runs back between them; the beam's middle is the origin, sizes in withers."""
    from horse import DYE as D, Kit, TIMBER, fine; K = Kit(); g = gap; D = dict(D, wood=C_('#5f422a')); K.tube(fine([(0, -g - .27, -.012), (0, -g, .022), (0, 0, -.018), (0, g, .022), (0, g + .27, -.012)], 6), .036, lambda t: D['wood'], 8)
    for y in (g, -g):
        for q in (.155, -.155): K.tube([(0, y + q, .075), (.012, y + q * 1.02, -.27)], .015, D['wood'], 6)
        K.tube(fine([(.012, y - .155, -.24), (.03, y - .09, -.34), (.035, y, -.37), (.03, y + .09, -.34), (.012, y + .155, -.24)], 5), .011, D['cream'], 6)
    K.tube(fine([(.10, 0, -.030), (-.20, 0, -.11), (back * .6, 0, -low * .62), (back, 0, -low)], 6), .030, D['wood'], 8); K.tube([(-.02, -.045, -.05), (.0, 0, .03), (.02, .045, -.05)], .016, D['cream'], 6); K.make(TIMBER, parent)


class Team:
    """Two of them under one yoke."""
    def __init__(self, name): self.pair = [Beast(name), Beast(name)]; self.B = self.pair[0].B; self.gap = .345; self.root = joint(); yoke(self.root, self.gap)

    def pose(self, item, d, scale):
        z = []; m = Matrix.Rotation(R(45 * d), 3, 'Z')
        for i, (b, y) in enumerate(zip(self.pair, (1, -1))):
            it = (item[0], (item[1] + .40 * i) % 1) if isinstance(item, tuple) else item; b.pose(pose_of(self.B, it, d), d, scale); b.root.location = m @ Vector((0, y * self.gap * scale, 0)); v = b.shape; k = (abs(v[:, 0] - NAPE) < .035) & (abs(v[:, 1]) < .05); z.append(v[k, 2].max())
        self.root.rotation_euler = (R(8) * 0, 0, R(45 * d)); self.root.scale = (scale,) * 3; self.root.location = m @ Vector((NAPE * scale, 0, (sum(z) / 2 + .022) * scale)); bpy.context.view_layer.update()


NAPE = .430           # where the yoke lies, before the hump
BACK = (4, 5, 6)      # in these directions it falls to the other side, so that it always lies with its legs towards us: with the back towards us they would seem to stand up in the air
def pose_of(B, item, d):
    if isinstance(item, tuple): return item[0].frame(B, item[1])[0]
    if isinstance(item, str): return moves_beasts.fall(1 if d in BACK else -1)[int(item[4:])]
    return item


def picture(ground):
    """One frame, as pixel_art.py makes those of the soldiers: colour, outline, shadow."""
    import pixel_art as pa; pa.trim(ground); rgb, cov, sh = render_layers(ground, pa.SW, pa.SH); rgb, s = crisp(rgb, cov); near, legs = pa.touch(ground); sh = np.maximum(sh, legs); return rgb, s, np.where(near > .15, np.maximum(sh, near * 2), sh)


def surface():
    """The water: hides all that is below it."""
    m = bpy.data.materials.new('hole'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); m.node_tree.links.new(N.new('ShaderNodeHoldout').outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    o = mesh([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], m); o.visible_shadow = o.visible_diffuse = False; o['earth'] = 1


def afloat(rgb, s, sh, v, d, U, ax, ay, n):
    """In the water, at sprite size: the mirror image, worked out from the skin itself and broken by small waves, and light where the hide parts the water. n: which picture, so that the waves differ."""
    from beasts_look import game_view; r, u = (np.array(q) for q in game_view(d)); H, W = s.shape; f = np.random.default_rng(1).random((len(v), 2)) - .5
    def dots(p, wide=0): on = np.zeros((H, W), bool); x, y = (p @ r * U + ax).astype(int), (ay - p @ u * U).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H); on[y[ok], x[ok]] = True; return on
    near = lambda q: q | np.roll(q, 1, 0) | np.roll(q, -1, 0) | np.roll(q, 1, 1) | np.roll(q, -1, 1)
    up = v[v[:, 2] > 0]; m = near(dots(up * (1, 1, -1))); m = ~near(~m); Y, X = np.mgrid[:H, :W]; far = np.maximum(0, Y - ay - 6) / 26
    wave = np.sin(Y * 2.1 + .7 * np.sin(X * .16 + n * 1.3) + n); m = np.stack([np.roll(m[y], int(round(1.3 * math.sin(y * 1.25 + n * .9)))) for y in range(H)]) & (wave > -.75 + .8 * np.clip(far, 0, 1)); sh = np.where(m & ~s, .30, 0)
    at = v[abs(v[:, 2]) < .016] * (1, 1, 0); line = near(dots(at)) & ~s; ring = line & (np.sin(X * .45 + n * 1.7) + np.sin(X * .19 + Y * .5) > -.55)
    c = rgb.copy(); c[ring] = (150, 172, 160); s2 = s | ring; edge = s & (np.roll(line, -1, 0) | np.roll(line, -2, 0)); c[edge] *= .62; return c, s2, sh


def picked(name):
    """The movements to render, all or those asked for by ANIM and FR."""
    M, play = moves_beasts.moves(name); only, few = os.environ.get('ANIM'), os.environ.get('FR'); return {an: [v[int(i)] for i in few.split(',') if int(i) < len(v)] if few else v for an, v in M.items() if not only or an in only.split(',')}, play


def frame_size(name):
    import pixel_art as pa; pa.SIZE = SIZE; pa.SW, pa.SH, pa.SAX, pa.SAY = fit(*KINDS[name].get('px', (280, 270, 132, 172)))


def render(name, dirs):
    """(direction, frame) -> colour, outline, shadow."""
    import pixel_art as pa; frame_size(name); S = KINDS[name]; M, _ = picked(name); g = scene(pa.SW, pa.SH, pa.SAX, pa.SAY); sc = bpy.context.scene; sc.cycles.samples = int(os.environ.get('SAMPLES', 8)); sc.render.threads_mode = 'FIXED'; sc.render.threads = 1
    b = Team(S['team']) if 'team' in S else Beast(name); raw, n = {}, 0; 'sunk' in S and surface()
    for an, items in M.items():
        for it in items:
            for d in dirs: b.pose(it if 'team' in S else pose_of(b.B, it, d), d, S['tall'] / SIZE); raw[d, n] = pa.settle(*picture(g), an == 'die'); raw[d, n] = afloat(*raw[d, n], b.shape, d, S['tall'] * 90.51, round(pa.SAX * SIZE), round(pa.SAY * SIZE), n) if 'sunk' in S else raw[d, n]
            n += 1
        print(name, *dirs, an, n, flush=True)
    if os.path.exists(TMP): os.remove(TMP)
    return raw


def save(name, d):
    v = render(name, [d]); np.savez_compressed(os.path.join(OUT, '%s_%d.npz' % (name, d)), **{'%s%d' % (k, n): a for (_, n), t in v.items() for k, a in zip('csh', t)}); print('saved', name, d, len(v))


def trimmed(v):
    """A frame cut to what is on it, and where that was: whole, all of them would fill the memory."""
    ys, xs = np.where(v[1] | (v[2] > .05)); y, x = max(0, ys.min() - 1), max(0, xs.min() - 1); return [c[y:ys.max() + 2, x:xs.max() + 2].copy() for c in v], (int(x), int(y))


def finish(name, raw=None, dirs=range(8)):
    import pixel_art as pa; frame_size(name); S = KINDS[name]; M, play = picked(name); W, H = round(pa.SW * SIZE), round(pa.SH * SIZE); ax, ay = round(pa.SAX * SIZE), round(pa.SAY * SIZE); anims, n = {}, 0
    for an, v in M.items(): anims[an] = [n, len(v)]; n += len(v)
    if raw is None:
        raw = {}
        for d in dirs: z = np.load(os.path.join(OUT, '%s_%d.npz' % (name, d))); assert len(z.files) == 3 * n, (name, d, len(z.files)); raw.update({(d, i): trimmed([z[k + str(i)] for k in 'csh']) for i in range(n)})
    else: raw = {k: trimmed(v) for k, v in raw.items()}
    if name in ('cock', 'hen', 'peacock', 'peahen'):      # dark feathers with a violet gleam would be taken for the owner's cloth
        for v, _ in raw.values(): c = v[0]; c[..., 1] = np.maximum(c[..., 1], np.maximum(c[..., 0], c[..., 2]) * .66)
    pal = palette_of([v[:2] for v, _ in raw.values()], S.get('colours', 56)); cut = {}
    for k, (v, (x, y)) in raw.items():
        im = sprite(*v, pal); q = im.getchannel('A').getbbox(); im = im.crop(q); q = (q[0] + x, q[1] + y, q[2] + x, q[3] + y); cut[k] = (im, ax - q[0], ay - q[1])
        if q[0] == 0 or q[1] == 0 or q[2] == W or q[3] == H: print('CLIPPED', name, k, q)
    pack(name, cut, dirs, n, dict(pixel=DENS, dirs=len(dirs), anims=anims, play={k: v for k, v in play.items() if k in anims}, **{k: round(v[0][0].stride * S['tall'], 3) for k, v in moves_beasts.moves(name)[0].items() if k in ('run', 'bound', 'trot', 'leap')}, stride=round((moves_beasts.moves(name)[0].get('walk') or moves_beasts.moves(name)[0]['pull'])[0][0].stride * S['tall'], 3) if 'sunk' not in S else 1))


def pack(name, cut, dirs, n, info):
    W = 2048; x = y = row = 0; pos = {}
    for k in sorted(cut, key=lambda k: -cut[k][0].height):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row))
    for k, p in pos.items(): sheet.paste(cut[k][0], p)
    save_png(sheet, os.path.join(OUT, name + '.png')); info['frames'] = [[*pos[d, f], *cut[d, f][0].size, *cut[d, f][1:]] for d in dirs for f in range(n)]; json.dump(info, open(os.path.join(OUT, name + '.json'), 'w'), separators=(',', ':')); print('done', name, sheet.size)


def install():
    import glob, shutil, fcntl; m = {}
    for j in sorted(glob.glob(os.path.join(OUT, '*.json'))): n = os.path.basename(j)[:-5]; e = json.load(open(j)); assert e['dirs'] == 8, n; shutil.copy(os.path.join(OUT, n + '.png'), os.path.join(SPR, 'life_%s.png' % n)); m[n] = e
    k = os.open(SPR, os.O_RDONLY); fcntl.flock(k, fcntl.LOCK_EX); p = os.path.join(SPR, 'life.json'); old = json.load(open(p)) if os.path.exists(p) else {}; old.update(m); json.dump(old, open(p + '.new', 'w'), separators=(',', ':'), sort_keys=True); os.replace(p + '.new', p); os.close(k); print('installed', *m)


import moves_beasts
if __name__ == '__main__':
    sys.modules['beasts'] = sys.modules['__main__']
    if WHAT == 'install': install()
    elif len(sys.argv) > 3 and sys.argv[3] == 'look': import beasts_look; beasts_look.look(WHAT, OUT, os.environ.get('ANIM'))
    elif WHAT.endswith(':pack'): finish(WHAT[:-5], dirs=[int(d) for d in os.environ.get('DIRS', '0,1,2,3,4,5,6,7').split(',')])
    elif ':' in WHAT: save(WHAT[:-2], int(WHAT[-1]))
    else: ds = [int(d) for d in os.environ.get('DIRS', '0,1,2,3,4,5,6,7').split(',')]; finish(WHAT, render(WHAT, ds), ds)
