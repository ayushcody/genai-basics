# usage: python3 mk.py script.json outdir -> outdir/dur.json, outdir/caps.json (caption phrases timed by character count)
import sys,json,wave,re
sf,od=sys.argv[1],sys.argv[2]
S=json.load(open(sf));D=[];C=[]
for i,t in enumerate(S):
    w=wave.open(f"{od}/vo{i+1}.wav");d=w.getnframes()/w.getframerate();D.append(round(d,2))
    ph=[p.strip() for p in re.split(r'(?<=[.,:;?])\s+',t) if p.strip()]
    m=[]
    for p in ph:
        if m and len(m[-1])<28:m[-1]+=' '+p
        else:m.append(p)
    tot=sum(len(p) for p in m);acc=0;cs=[]
    for p in m:
        cs.append([round(acc/tot*d,2),p]);acc+=len(p)
    C.append(cs)
json.dump(D,open(f"{od}/dur.json",'w'));json.dump(C,open(f"{od}/caps.json",'w'))
print(D,sum(D))
