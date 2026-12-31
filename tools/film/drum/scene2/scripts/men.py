"""One entry per man: everything that makes him different stands here."""
MEN={
'gunner':dict(
  shape=dict(age=.45,muscle=.66,weight=.56,height=.05,race=(.55,.15,.30),targets={
    'nose/nose-hump-incr':.70,'nose/nose-scale-vert-incr':.35,'nose/nose-point-down':.45,'nose/nose-width1-decr':.2,'nose/nose-width3-incr':.45,'nose/nose-scale-depth-incr':.35,'nose/nose-nostrils-width-incr':.2,
    'eyebrows/eyebrows-trans-down':.35,'eyebrows/eyebrows-trans-forward':.45,'forehead/forehead-trans-backward':.2,
    '*eyes/eye-push1-in':.0,'*eyes/eye-bag-incr':.45,'*eyes/eye-bag-out':.3,'*eyes/eye-scale-incr':.15,
    '*cheek/cheek-bones-incr':.95,'*cheek/cheek-inner-decr':.30,'*cheek/cheek-volume-decr':.15,'head/head-scale-horiz-incr':.40,'asym/asym-nose-1-l':.8,'asym/asym-nose-4-l':.5,'asym/asym-eye-3-l':.5,'asym/asym-mouth-1-r':.5,'asym/asym-jaw-1-l':.4,
    'chin/chin-width-incr':.3,'chin/chin-prominent-incr':.25,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-laugh-lines-in':.15,'mouth/mouth-angles-down':.35,
    'head/head-age-incr':.35,
    'expression/units/caucasian/eye-left-opened-up':.10,'expression/units/caucasian/eye-right-opened-up':.25,'expression/units/caucasian/eyebrows-left-down':.55,'expression/units/caucasian/eyebrows-right-down':.55,'head/head-rectangular':.25,'head/head-fat-decr':.25,'neck/neck-scale-horiz-incr':.15}),
  hair=dict(grey=.22,beard=dict(n=19000,chin=.050,side=.013),moustache=dict(n=4200,len=.036,up=.45,twist=.6),brows=dict(n=1200)),
  turban=dict(thick=.9),
  coat_col=(.50,.31,.105), coat=dict(crumple=1.35), trousers=dict(crumple=1.5), turban_col=(.235,.024,.017),
  skin=dict(tone=(.60,.47,.345),dark=.52,oil=.6),
),
}
import copy
def like(base,**k):
    """a new man from another one: dictionaries are laid over, everything else replaced"""
    m=copy.deepcopy(MEN[base])
    for a,b in k.items():
        if isinstance(b,dict) and isinstance(m.get(a),dict): m[a]={**m[a],**b}
        else: m[a]=b
    return m
AIM={'expression/units/caucasian/eye-left-slit':.30,'expression/units/caucasian/eyebrows-left-down':.55,'expression/units/caucasian/eyebrows-right-down':.55}
MEN['elder']=like('gunner',shape=dict(age=.85,muscle=.55,weight=.72,height=-.25,race=(.45,.30,.25),targets={**AIM,
    'nose/nose-scale-horiz-incr':.55,'nose/nose-volume-incr':.5,'nose/nose-point-down':.6,'nose/nose-hump-incr':.25,'*cheek/cheek-volume-incr':.35,'*eyes/eye-bag-incr':.9,'head/head-round':.45,'head/head-age-incr':.6,'mouth/mouth-lowerlip-volume-incr':.4,'chin/chin-width-incr':.6,'asym/asym-nose-2-r':.6,'asym/asym-jaw-2-r':.6,'neck/neck-double-incr':.5,'eyebrows/eyebrows-trans-forward':.6}),
  hair=dict(grey=.85,beard=dict(n=19000,chin=.075,side=.024,curl=.6),moustache=dict(n=5200,len=.046,up=.25,twist=.35),brows=dict(n=1500)),turban=dict(seed=11,thick=1.15,n=15),turban_col=(.62,.56,.46),
  coat_col=(.66,.60,.50),pattern=('dots',{}),trim_col=(.30,.04,.03),sash_col=(.28,.035,.03),skin=dict(tone=(.66,.52,.40),dark=.35,oil=.4,lines=1.3,dust=.6),skirt=dict(hem=.46,seed=8,flutes=23),pose=dict(yaw=-42,tilt=9),coat=dict(waist=.115))
MEN['youth']=like('gunner',shape=dict(age=.05,muscle=.60,weight=.34,height=.35,race=(.40,.25,.35),targets={**AIM,
    'nose/nose-scale-vert-incr':.15,'nose/nose-width1-incr':.3,'nose/nose-point-up':.15,'nose/nose-curve-concave':.2,'*eyes/eye-scale-incr':.35,'*cheek/cheek-bones-incr':.45,'head/head-oval':.5,'mouth/mouth-lowerlip-volume-incr':.5,'mouth/mouth-upperlip-volume-incr':.35,'chin/chin-prominent-incr':.3,'asym/asym-eye-2-r':.5,'asym/asym-mouth-2-l':.4,'eyebrows/eyebrows-trans-forward':.25}),
  hair=dict(grey=0,beard=None,moustache=dict(n=2300,len=.024,up=.30,twist=.25),brows=dict(n=1300)),turban=dict(seed=23,thick=.8,n=11),turban_col=(.50,.27,.035),
  coat_col=(.085,.135,.085),pattern=('flowers',{}),trim_col=(.45,.26,.06),sash_col=(.45,.20,.04),skin=dict(tone=(.56,.42,.30),dark=.62,oil=.7,lines=.15,dust=.5),skirt=dict(hem=.36,seed=14,flutes=30),pose=dict(yaw=-52,tilt=13))
MEN['scarred']=like('gunner',shape=dict(age=.55,muscle=.85,weight=.60,height=.10,race=(.30,.45,.25),targets={**AIM,
    'nose/nose-scale-horiz-incr':.4,'nose/nose-width2-incr':.6,'nose/nose-hump-incr':.9,'head/head-square':.6,'*cheek/cheek-bones-incr':1.0,'*cheek/cheek-inner-decr':.6,'forehead/forehead-trans-backward':.4,'eyebrows/eyebrows-trans-forward':.8,'chin/chin-prominent-incr':.5,'chin/chin-width-incr':.7,'mouth/mouth-scale-horiz-incr':.4,'asym/asym-nose-3-l':1.0,'asym/asym-cheek-1-r':.6,'head/head-age-incr':.4}),
  hair=dict(grey=.08,beard=dict(n=11000,chin=.016,side=.008,cheekline=.004,curl=.7),moustache=dict(n=5600,len=.050,up=.75,twist=1.0),brows=dict(n=1700)),turban=dict(seed=31,thick=1.0,n=12),turban_col=(.045,.06,.12),
  coat_col=(.34,.055,.035),pattern=('dots',dict(col=(.70,.60,.44),period=.024,r=.0034)),trim_col=(.55,.38,.12),sash_col=(.55,.47,.34),skin=dict(tone=(.50,.40,.31),dark=.78,oil=.8,lines=1.,dust=.7),skirt=dict(hem=.42,seed=21,flutes=25),pose=dict(yaw=-46,tilt=10))
# the old drummer of the film "The Drum": bare arms and chest, sinewy, grey
MEN['drummer']=like('gunner',shape=dict(age=.72,muscle=1.,weight=.52,height=-.05,race=(.42,.33,.25),targets={
    'nose/nose-scale-horiz-incr':.35,'nose/nose-hump-incr':.65,'nose/nose-point-down':.55,'nose/nose-scale-vert-incr':.3,'nose/nose-width3-incr':.4,'eyebrows/eyebrows-trans-forward':.75,'eyebrows/eyebrows-trans-down':.25,'forehead/forehead-trans-backward':.25,'*eyes/eye-bag-incr':.75,'*eyes/eye-bag-out':.35,
    '*cheek/cheek-bones-incr':1.0,'*cheek/cheek-inner-decr':.65,'*cheek/cheek-volume-decr':.35,'head/head-age-incr':.65,'head/head-rectangular':.3,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-angles-down':.2,'chin/chin-width-incr':.35,
    'asym/asym-nose-2-r':.7,'asym/asym-jaw-2-r':.5,'asym/asym-eye-3-l':.6,'asym/asym-mouth-1-r':.4}),
  hair=dict(grey=.93,beard=dict(n=19000,chin=.062,side=.020,curl=.55),moustache=dict(n=5000,len=.040,up=.22,twist=.30),brows=dict(n=1500)),turban=dict(seed=17,thick=1.05,n=15),turban_col=(.155,.016,.013),
  skin=dict(tone=(.56,.44,.335),dark=.72,oil=.85,lines=1.5,dust=.25))
# scene 2 of The Drum: the same gunman, his lips pointed to blow; the cloth cut a little calmer
MEN['blower']=like('gunner',shape=dict(MEN['gunner']['shape'],targets={**MEN['gunner']['shape']['targets'],'expression/units/caucasian/mouth-pursing':1.0,'expression/units/caucasian/mouth-protusion':.25,'expression/units/caucasian/mouth-compression':.35,'expression/units/caucasian/eye-left-opened-up':0.,'expression/units/caucasian/eye-right-opened-up':0.,'expression/units/caucasian/eye-left-slit':.26,'expression/units/caucasian/eye-right-slit':.22,'expression/units/caucasian/eyebrows-left-down':.85,'expression/units/caucasian/eyebrows-right-down':.85,'*cheek/cheek-volume-decr':0.,'*cheek/cheek-volume-incr':.12}),stance='blow',turban=dict(fan=False),pose=dict(nod=14,turn=-7),coat=dict(crumple=1.05),trousers=dict(crumple=.45,long=.18),frames=(20,58))

# the young rider of The Drum: first beard, white coat, saffron turban
MEN['rider']=like('gunner',iris=(.021,.0085,.0038),shape=dict(age=.02,muscle=.40,weight=.36,height=.16,race=(.55,.08,.37),targets={
    'torso/torso-scale-horiz-decr':.35,'torso/measure-shoulder-dist-decr':.45,'torso/torso-muscle-pectoral-decr':.5,'torso/torso-vshape-decr':.35,
    'nose/nose-hump-incr':.20,'nose/nose-scale-vert-incr':.20,'nose/nose-width1-decr':.25,'nose/nose-point-down':.15,'*eyes/eye-scale-incr':.55,'*cheek/cheek-bones-incr':.30,'*cheek/cheek-inner-decr':0.,'*cheek/cheek-volume-incr':.12,'head/head-oval':.45,'mouth/mouth-lowerlip-volume-incr':.35,'mouth/mouth-upperlip-volume-incr':.15,'chin/chin-prominent-incr':.35,'chin/chin-width-incr':.2,'eyebrows/eyebrows-trans-forward':.12,'eyebrows/eyebrows-trans-down':.05,
    'asym/asym-eye-2-r':.4,'asym/asym-mouth-2-l':.35,'asym/asym-nose-1-l':.4,'expression/units/caucasian/eyebrows-left-down':.08,'expression/units/caucasian/eyebrows-right-down':.08,'head/head-age-decr':.6}),
  hair=dict(grey=0,beard=dict(n=1500,chin=.0075,side=.0050,cheekline=-.010,curl=.45),moustache=dict(n=620,len=.0085,up=.05,twist=.05),brows=dict(n=950)),turban=dict(seed=4,thick=.85,n=12,fan=False),turban_col=(.52,.235,.030),
  coat_col=(.72,.69,.62),pattern=('dots',dict(col=(.50,.34,.13),period=.030,r=.0030)),trim_col=(.30,.045,.028),sash_col=(.30,.040,.028),skin=dict(tone=(.62,.48,.355),dark=.25,oil=.5,lines=.05,dust=.35),
  stance='stand',coat=dict(crumple=1.05),trousers=dict(crumple=.45,long=.18),frames=(20,58))
# the far line of scene 6b: blue and grey, no gun (scene6b.bare takes it away)
MEN['far1']=like('scarred',stance='slack',pose=dict(open=1.,turn=16),coat_col=(.060,.085,.150),turban_col=(.36,.37,.38),trouser_col=(.20,.20,.20),sash_col=(.16,.16,.17),pattern=('plain',{}))
MEN['far2']=like('youth',stance='slack',pose=dict(open=1.6,turn=-22),coat_col=(.17,.19,.21),turban_col=(.055,.075,.14),trouser_col=(.16,.17,.19),sash_col=(.05,.065,.12),pattern=('plain',{}))
