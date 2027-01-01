import sys,glob; from join import film      # the gate was filmed from 6.4 s of its scene on (shoot2.sh 5_story 6.4 15)
O=sys.argv[1]; w=lambda n:O+'/words/%s_00.png'%n
film(sys.argv[2],[(O+'/out/5_climb.mp4',0,7.2),(O+'/out/5_story.mp4',0,8.6)],[(w('s1'),.05,3.4,.69,.9),(w('s2'),3.6,7.05,.69,.9),(w('s3'),7.35,9.5,.24,.9),(sorted(glob.glob(O+'/words/name_*.png')),14.,15.8,.42,.8)],loop=.3,rate=11.6,crf=18.5,sound=O+'/5.wav')
