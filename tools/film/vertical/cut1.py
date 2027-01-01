import sys,glob; from join import film
O=sys.argv[1]; film(sys.argv[2],[(O+'/out/1_burst.mp4',0,1.6),(O+'/out/1_shields.mp4',0,2.5),(O+'/out/1_charge.mp4',0,8.7)],[(O+'/words/hold_00.png',1.75,3.95,.25,.6),(sorted(glob.glob(O+'/words/name_*.png')),11.1,12.8,.42,.78)],loop=.3,rate=14,crf=18.5,sound=O+'/1.wav')
