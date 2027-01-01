"""The sand sign's end for version B of scene 1 (tools/film/drum/figure/scene1near.py): SAND_END=near python sand.py draw|join ...
Nothing is fitted by eye: camera, lamps and the place and size of every grain on the skin are those of that script, in the sign's own measure (radius of the drum 1, there .50 m; x to his left, y towards him, z up from the skin).
When that script changes its KEYS, its sand() or the SPOT of greatdrum.py, change the three here too. NEAR_T0: the second of scene 1 at which the sign ends (0 = its picture 0)."""
import math,os,numpy as np
R0=.50; TILT=math.radians(9); T0=float(os.environ.get('NEAR_T0',0)); SPOT=np.array([(-.115,.005),(.115,.005)])
KEYS=[(-1,-.620,-.235,.098, .03,.020,.090, 30),(1.25,-.598,-.228,.095, .03,.020,.092, 30),(1.62,-.590,-.225,.094, .03,.020,.150, 30),(1.84,-.586,-.223,.093, .03,.020,.155, 30),(2.03,-.580,-.221,.090, .03,.020,.078, 30),(3.0,-.545,-.208,.086, .03,.018,.082, 30),(3.25,-.537,-.206,.085, .03,.017,.084, 30),(3.62,-.524,-.201,.083, .03,.016,.142, 30),(3.84,-.515,-.198,.082, .03,.016,.146, 30),(4.05,-.500,-.192,.074, .02,.012,.062, 30),(5.1,-.440,-.170,.060, .02,.005,.070, 30)]
FOCUS=np.array([-.085,0,.02])/R0; STOP=5.0*R0      # the same blur in a drum twice as large
LAMPS=[(17.,(1,.56,.27),(.90,.02,.20),(0,0,0),.10),(9.,(.38,.56,1),(-.2,-1.3,1.1),(0,0,0),1.2),(2.,(1,.66,.40),(-.8,-.75,.45),(-.1,0,0),.3)]; EXPO=.6
def camera(t):
    """their camera at the second t of scene 1, as el, az, d, yaw, pit, rol, lens of sand.py"""
    from scipy.interpolate import PchipInterpolator as PI
    K=np.array(KEYS); k=PI(K[:,0],K[:,1:])(np.clip(t,K[0,0],K[-1,0])); C=k[:3]/R0; f=k[3:6]/R0-C; f/=np.linalg.norm(f); up=np.array([0,-math.sin(TILT),math.cos(TILT)]); r=np.cross(f,up); r/=np.linalg.norm(r)
    d=np.linalg.norm(C); az=math.atan2(C[1],C[0])+math.pi/2; az=(az+math.pi)%(2*math.pi)-math.pi; f0=-C/d; r0=np.array([math.cos(az),math.sin(az),0]); u0=np.cross(r0,f0); y=math.atan2(f@r0,f@f0); q=math.asin(f@u0); f1=f0*math.cos(y)+r0*math.sin(y); r1=np.cross(f1,u0); u2=np.cross(r1,f)
    return dict(el=math.asin(C[2]/d),az=az,d=d,yaw=y,pit=q,rol=math.atan2(r@u2,r@r1),lens=float(k[6]))
def grains(n=26000):
    """where the sand lies in picture 0 of scene 1, and how large each grain is"""
    r=np.random.default_rng(77); m=n*3//4; p=np.r_[SPOT[r.integers(0,2,m)]+r.normal(0,.085,(m,2)),r.uniform(-.48,.48,(n-m,2))]; p=p[np.hypot(*p.T)<.470]; s=np.minimum(.0014,r.lognormal(math.log(.00036),.55,len(p))); return p/R0,s/R0
