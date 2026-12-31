import sys,glob; from join import film
O=sys.argv[1]; film(sys.argv[2],[(O+'/out/2_wall_a.mp4',0,1.8),(O+'/out/2_wall_b.mp4',0,10.6)],[(O+'/words/one_00.png',.2,1.75,.215,.6),(sorted(glob.glob(O+'/words/name_*.png')),10.9,12.4,.42,.74)],loop=.3,crf=18.5,sound=O+'/2.wav')
