"""The few who are seen near: dressed riders of the opening film (opening_army.Rider with opening_dress), in our colours or theirs."""
import numpy as np, opening_army as OA, opening_dress as OD, opening_film as OF, opening_land as LA
from opening_people import lin3
COLD=[dict(coat='#5b6676',ink='#aab4c0',edge='#2c3644',edge2='#8d97a3',print='vine',over='mail',head='helmet',legs='#6d7076',sash='#28323f',sash2='#8b95a0',turban='#39434f',turban2='#9aa3ad',beard='full',hair='#14110f',grey=0.,skin='#7a4a2e',hem=.12,wide=1.),
      dict(coat='#3d4d66',ink='#9aa8ba',edge='#1e2733',edge2='#8a98aa',print='buti',over=None,head='turban',legs='#80838a',sash='#1f2937',sash2='#9aa3ad',turban='#8d949d',turban2='#3c4754',beard='full',hair='#1b140f',grey=.1,skin='#845233',hem=.14,wide=1.03),
      dict(coat='#767d88',ink='#2b3644',edge='#26303d',edge2='#aab4c0',print='stripe',over='quilt',quilt='#2b3a50',head='turban',legs='#5d626b',sash='#37465a',sash2='#a3acb6',turban='#2c3a4e',turban2='#8b95a0',beard='short',hair='#17110d',grey=0.,skin='#8a5636',hem=.11,wide=.98),
      dict(coat='#4b5a5f',ink='#b0bcc0',edge='#27343a',edge2='#8f9ba0',print='dots',over='mail',head='helmet',legs='#777a7c',sash='#2a363c',sash2='#98a2a6',turban='#44525a',turban2='#a5adb0',beard='full',hair='#1b140f',grey=.3,skin='#7f4f31',hem=.13,wide=1.)]
FIRST=len(OD.MEN); OD.MEN+=COLD
def cold(R):
    """saddle cloth and tassels without red"""
    for p in R.p:
        if p['name'] in ('saddlecloth','tassel','brow','collar'): l=np.asarray(p['col']).mean(1,keepdims=True); p['col']=l*np.array((.62,.80,1.10))
    return R
