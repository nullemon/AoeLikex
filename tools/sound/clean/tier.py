import re
s=open(__import__('os').environ.get('SRCDOC',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '../../../docs/sound-sources.md'))).read()
g=lambda k:set(re.findall(r'\b\d{4,6}\b',re.search(re.escape(k)+r'.*?:\*\*(.*)',s)[1].split(' On ')[0]))  # what is told after the list ("On 29 December ...") does not belong to it
A,B,C=g('**CC0 seen on the recording'),g('**CC0 seen only on other'),g('**Nothing found'); B-={'2014'}
D=set("82801 400997 401041 401126 401198 400113 400115 400116 386007 428103 165532 177045".split())
ROW={}  # numbers of four to six digits in the last column; the year in 'made anew on 28 December 2026' is none of them
for l in s.split('## Effects')[1].split('## The recordings')[0].splitlines():
    m=re.match(r'\| `(\w+)` \|(.*)\|\s*$',l)
    if m: ROW.setdefault(m[1],[]).append((l.split('|')[3].strip(),[i for i in re.findall(r'\b\d{4,6}\b',l.split('|')[-2]) if i!='2026'],l.split('|')[-2].strip()))
if __name__=='__main__':
    print(len(A),len(B),len(C))
    for k,v in ROW.items():
        for t,r,w in v: r=set(r); print(k,t,'DOUBT' if r&D else 'nothing found:'+' '.join(sorted(r&C)) if r&C else 'CLEAN', '' if r else w, 'unlisted '+str(r-A-B-C-D) if r-A-B-C-D else '')
