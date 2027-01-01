import sys,glob; from join import film      # 4_monsoon filmed --from 0 --to 8, 4_near --from 8 --to 16.4
O=sys.argv[1]; film(sys.argv[2],[(O+'/out/4_monsoon_0-8.mp4',0,8),(O+'/out/4_near_8-16.4.mp4',0,8.4)],[(sorted(glob.glob(O+'/words/name_*.png')),14.4,16.4,.72,.72)],loop=.35,rate=11.3,crf=18.5,sound=O+'/4.wav')
