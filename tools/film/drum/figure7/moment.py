"""moment.py 7|10 folder_of_scripts picture width samples folder     draws at most ONE missing moment of the picture, then ends with 7 if more are missing (Blender keeps the memory of every moment it has drawn). The last run joins them"""
import sys; S=sys.argv.pop(1); sys.path.insert(0,sys.argv.pop(1)); i=sys.argv[1]; sys.argv.insert(2,i)
if S=='7': import scene7 as s; speed,when=s.speed,s.when
if S=='7' and __import__('os').environ.get('FIVE'): speed=lambda t:3.8      # FIVE=1: five moments for a quiet picture of scene 7 too
if S!='7': import scene10a_new as s; speed,when=(lambda t:3.8),None      # 10a: five moments for every picture
n=[0]; d0=s.draw
def draw(*a,**k):
    if n[0]: sys.stdout.flush(); sys.exit(7)
    n[0]+=1; return d0(*a,**k)
s.day.film(draw,speed,12,.5,.5,.016,when)
