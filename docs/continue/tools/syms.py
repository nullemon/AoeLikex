# laptop symbols (art/new/hd/ui) -> game assets/ui
import os; from PIL import Image
S='/tmp/claude-0/s/147468862314/scratchpad/art/new/hd/ui/'; O='/home/user/AoeLikex/assets/ui/'
def im(n,s): return Image.open(S+n+'.png').convert('RGBA').resize((s,s),Image.LANCZOS) if s!=192 else Image.open(S+n+'.png').convert('RGBA')
for f in os.listdir(S):
    n=f[:-4]
    if not f.endswith('.png'): continue
    if n.startswith('i_') and n!='i_dismiss': im(n,192).save(O+f,optimize=True)
    elif n.startswith('s_'): im(n,128).save(O+n+'.webp',quality=92,method=6)
for r in ('food','wood','stone','iron'):
    for suf,s in (('',120),('_l',192),('_s',60)): im(f'g_{r}_l',s).save(O+f'g_{r}{suf}.webp',quality=92,method=6)
im('g_people',120).save(O+'g_people.webp',quality=92,method=6); im('g_people',28).save(O+'g_people_1x.webp',quality=92)
im('g_dismiss',192).save(O+'g_dismiss.webp',quality=92,method=6); im('g_dismiss',52).save(O+'g_dismiss_1x.webp',quality=92)
