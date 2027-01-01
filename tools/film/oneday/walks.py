import json,glob,os
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/walk/*.json'))):
    q=json.load(open(f)); print('==',os.path.basename(f)[:-5],q['figures'],'figures,',q['pictures'],'pictures', 'uneven:' if q['uneven'] else '', q['uneven'] or '')
    for r in q['faults']: print('   ',r[0],r[1],r[2],f'{r[3]}-{r[4]}s n{r[5]} {r[6]}',r[7])
