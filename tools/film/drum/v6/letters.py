"""The bronze letters of version 2 with the words of version 6.  python letters.py <out folder> [name ...]     (run from the top folder)"""
import sys, os, re
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; only = sys.argv[2:]; os.makedirs(out, exist_ok=True)
W = dict(defend=('Defend the Kingdom.', 1.), repel=('Repel the Invaders.', 1.), king=('Outthink Every King', 1.), field=('Command Every Battlefield', 1.), n16=('16 Legends.', 1.), n69=('69 Battles.', 1.), name=('Legends of India', 1.), sub=('A Historical Grand Strategy Game', .3), soon=('Coming Soon', 1.), wish=('Wishlist Now on Steam', .5), kang=('Kang Way Games', 1.),
 r1=('King Porus', 1.), r2=('Samrat Ashoka', 1.), r3=('Samudragupta', 1.), r4=('Maharana Pratap', 1.), r5=('Chhatrapati Shivaji Maharaj', 1.), r6=('Peshwa Bajirao', 1.), y1=('326 BCE', .5), y2=('261 BCE', .5), y3=('350 CE', .5), y4=('1576 CE', .5), y5=('1674 CE', .5), y6=('1728 CE', .5), sun=(None, 1.))
s = open(H + '/../version2/letters.py').read(); s = re.sub(r"^T = dict\(.*\)$", lambda m: 'T = ' + repr(W), s, count=1, flags=re.M); assert repr(W) in s
s = s.replace("S.cycles.samples = 96", "S.cycles.samples = 64; S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('HERO_THREADS', 2))")
sys.argv = ['letters.py', H + '/../v4/bharat-title.ttf', H + '/../sunflag.png', out, *only]; exec(compile(s, 'letters', 'exec'))
