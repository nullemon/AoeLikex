"""Finds the scripts that are used again here and gives them in the right order: figure/ (grip, day), scene2/scripts (men, cloth, kit; laptop's branch), men/base."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); FILM=os.path.abspath(os.path.join(HERE,'..','..'))
FIG=os.path.join(FILM,'drum','figure'); S2=os.environ.get('SCENE2') or os.path.join(FILM,'drum','scene2','scripts')
if not os.path.exists(os.path.join(S2,'kit.py')): raise SystemExit('tools/film/drum/scene2/scripts is missing (it is on the branch claude/legends-handover-laptop); or set SCENE2 to that folder')
os.environ.setdefault('MH_DATA',os.path.join(FILM,'men','base','mpfb_data')); os.environ.setdefault('MH_SKIN',os.path.join(FILM,'men','base','textures')); os.environ.setdefault('HERO_TMP',os.path.join(FILM,'men','work'))
sys.path[:0]=[HERE,S2]
import mh, men, common, skin, hair, fabric, gun, cloth, body, kit, pose, world      # those of scene 2 first; what comes later from figure/ finds them already loaded
sys.path.append(FIG)
import grip
