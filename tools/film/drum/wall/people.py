"""The men of scenes 9 and 10. The young rider is the one of scene 2 (men.py there). Ours wear red, ochre and white; the others blue and grey, so that one always knows who is who."""
import base, copy, men
like=men.like
RIDER=copy.deepcopy(men.MEN['rider'])
F=dict(stance='stand',trousers=dict(crumple=.45,long=.18),beard_less=0)
def m(b,**k): c=like(b,**{**F,**k}); c['turban']={**c.get('turban',{}),'fan':False}; return c
RIDER['skirt']=dict(hem=.45,seed=3,flutes=27)
MEN={'rider9':RIDER,
 'A1':m('scarred',coat_col=(.30,.040,.026),pattern=('dots',dict(col=(.62,.46,.26),period=.030,r=.0032)),turban_col=(.46,.40,.30),sash_col=(.45,.27,.07),trim_col=(.50,.33,.10),skirt=dict(hem=.50,seed=5,flutes=25),coat=dict(crumple=1.1)),
 'A2':m('gunner',coat_col=(.50,.29,.085),turban_col=(.26,.028,.018),sash_col=(.24,.030,.022),trim_col=(.24,.030,.022),skirt=dict(hem=.48,seed=11,flutes=24)),
 'A3':m('youth',coat_col=(.62,.55,.44),pattern=('plain',{}),turban_col=(.33,.040,.024),sash_col=(.44,.20,.04),trim_col=(.33,.04,.024),skirt=dict(hem=.50,seed=15,flutes=26)),
 'E1':m('elder',coat_col=(.040,.070,.150),pattern=('plain',{}),turban_col=(.30,.32,.35),sash_col=(.22,.22,.22),trim_col=(.16,.17,.19),skirt=dict(hem=.48,seed=8,flutes=25),coat=dict(crumple=1.1),hair=dict(grey=.55)),
 'E2':m('gunner',shape=dict(men.MEN['gunner']['shape'],race=(.35,.35,.30),weight=.66),coat_col=(.155,.170,.190),pattern=('plain',{}),turban_col=(.045,.070,.135),sash_col=(.045,.070,.135),trim_col=(.05,.07,.13),skirt=dict(hem=.50,seed=21,flutes=24),turban=dict(seed=52,thick=1.05,n=14),hair=dict(grey=.05)),
 'E3':m('youth',coat_col=(.070,.105,.165),pattern=('dots',dict(col=(.36,.38,.40),period=.034,r=.0034)),turban_col=(.20,.215,.235),sash_col=(.10,.11,.13),trim_col=(.22,.24,.26),skirt=dict(hem=.49,seed=31,flutes=27)),
 'E4':m('scarred',coat_col=(.120,.128,.140),pattern=('plain',{}),turban_col=(.060,.085,.150),sash_col=(.05,.07,.12),trim_col=(.06,.08,.14),skirt=dict(hem=.50,seed=41,flutes=23)),
 'E5':m('gunner',shape=dict(men.MEN['scarred']['shape'],weight=.5),coat_col=(.050,.085,.165),pattern=('stripes',dict(col=(.22,.25,.30),col2=(.16,.18,.22))),turban_col=(.24,.255,.275),sash_col=(.16,.165,.18),trim_col=(.20,.21,.23),skirt=dict(hem=.49,seed=51,flutes=25),turban=dict(seed=71,thick=1.,n=13))}
