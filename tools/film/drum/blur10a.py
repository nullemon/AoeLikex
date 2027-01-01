# HERO_TMP=<work folder> HERO_GPU=0 PYTHONHASHSEED=0 python tools/film/drum/blur10a.py 960 977 1920 48 <folder>        (HERO_GPU=metal on a Mac)
"""Scene 10a with the same blur in every picture that has flying sand. first last width samples folder [step]; downwards: 976 964 1920 48 <folder> -1 draws 976, 975 ... 966 (it stops two above the second number).
scene10a_new.py is used unchanged; its rule gives 964, 968, 969 and 970 only one moment (the stick is slow there), and their sand stood sharp between blurred neighbours.
Only for 960 to 977: from 980 on the sand lies, use scene10a_new.py there.
A fresh machine needs: this branch; Python 3.13 with bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0; ffmpeg in the PATH (it joins the moments);
once before, with the same HERO_TMP:  python tools/film/drum/figure7/ranks.py   (makes ranks.blend, 112 MB, about a minute). SCENE2 and CARDLOCK unset.
File number = picture + 1000. Pictures and single moments (<folder>/moments) that exist are kept, so it can be stopped and started again."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'figure7'))
import scene10a_new as s
if __name__=='__main__': s.day.film(s.draw,lambda t: max(s.speed(t),1.11),12,.5,.5,.016)      # 1.1 is the limit for five moments
