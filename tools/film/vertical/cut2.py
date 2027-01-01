import sys,glob; from join import film
O=sys.argv[1]; c=O+'/out/2_wall_c.mp4'; film(sys.argv[2],[(O+'/out/2_wall_a.mp4',0,1.33333),(c,0,1,2),(c,1,9.7)],[(O+'/words/one_00.png',.1,1.2,.2,.85),(sorted(glob.glob(O+'/words/name_*.png')),10.3,12.0333,.42,.78)],loop=.3,rate=13.5,crf=18.5,sound=O+'/2.wav')
