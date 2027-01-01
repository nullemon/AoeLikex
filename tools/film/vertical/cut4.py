import sys,glob; from join import film
O=sys.argv[1]; film(sys.argv[2],[(O+'/out/4_monsoon.mp4',0,16.4)],[(sorted(glob.glob(O+'/words/name_*.png')),14.4,16.4,.42,.72)],loop=.5,rate=11.3,crf=18.5,sound=O+'/4.wav')
