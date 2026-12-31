import sys,glob; from join import film
O=sys.argv[1]; film(sys.argv[2],crf=18.5,clips=[(O+'/out/1_elephants.mp4',0,13.4)],[(O+'/words/hold_00.png',.95,3.15,.40,.5),(sorted(glob.glob(O+'/words/name_*.png')),11.5,13.4,.42,.74)],loop=.35,sound=O+'/1.wav')
