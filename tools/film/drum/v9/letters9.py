"""New bronze words for trailers 8, 9 and 10.   python letters9.py <out folder> [name ...]   (from the top folder; the letters themselves: version2/letters.py)"""
import sys, os, re
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; only = sys.argv[2:]; os.makedirs(out, exist_ok=True)
W = dict(subrt=('A Historical Real-Time Strategy Game', .3), like=("History Didn't Go Like That.", 1.), until=('Until Now.', 1.), years=('326 BCE to 1737 CE', 1.), over=('Over 2,000 Years of Indian History', .6), n69h=('69 Historical Battles', 1.), n16p=('16 Legends', 1.), over2=('Over 2,000 Years of History', .6), r7=('Emperor Krishnadevaraya', 1.), y7=('1520 CE', .5))
s = open(H + '/../version2/letters.py').read(); s = re.sub(r"^T = dict\(.*\)$", lambda m: 'T = ' + repr(W), s, count=1, flags=re.M); assert repr(W) in s
s = s.replace("S.cycles.samples = 96", "S.cycles.samples = 64; S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('HERO_THREADS', 2))")
sys.argv = ['letters.py', H + '/../v4/bharat-title.ttf', H + '/../sunflag.png', out, *only]; exec(compile(s, 'letters', 'exec'))
