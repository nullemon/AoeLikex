import sys,glob; from join import film
O=sys.argv[1]; w=lambda n:O+'/words/%s_00.png'%n
film(sys.argv[2],[(O+'/out/5_story.mp4',0,15)],[(w('s1'),.3,3.1,.25,.9),(w('s2'),3.3,6.0,.25,.9),(w('s3'),6.2,8.7,.25,.9),(sorted(glob.glob(O+'/words/name_*.png')),13.2,15,.42,.8)],loop=.4,crf=18.5,sound=O+'/5.wav')
