import sys,glob; from join import film
O=sys.argv[1]; w=lambda n:O+'/words/%s_00.png'%n
film(sys.argv[2],[(O+'/out/3_ages.mp4',0,14.4)],[(w(n),k*3.2+(.0 if k else .15),k*3.2+1.95,.2,.85) for k,n in enumerate(('gram','nagar','kila','shahi'))]+[(sorted(glob.glob(O+'/words/name_*.png')),12.8,14.4,.42,.78)],loop=.35,crf=19,sound=O+'/3.wav')
