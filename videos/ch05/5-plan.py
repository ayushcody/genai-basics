import sys,re,json,wave,struct
import numpy as np
sys.path.insert(0,'.');from scripts import CH5,CH6
ch=sys.argv[1];S={'5':CH5,'6':CH6}[ch]
w=wave.open(f'vo{ch}.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float);dur=len(x)/sr
win=int(sr*.05);env=np.array([np.sqrt(np.mean(x[i:i+win]**2)) for i in range(0,len(x)-win,win)])
# speech extent
th=env.max()*0.02;idx=np.where(env>th)[0];t0=idx[0]*.05;t1=(idx[-1]+1)*.05
def snap(t,r):
    a=max(0,int((t-r)/.05));b=min(len(env)-1,int((t+r)/.05));
    seg=np.convolve(env[a:b+1],np.ones(3)/3,'same');return (a+int(np.argmin(seg)))*.05+.025
phr=[];sc=[]
for si,s in enumerate(S):
    for p in [q.strip() for q in re.split(r'(?<=[.:?])\s+',s) if q.strip()]:
        phr.append((si,p))
tot=sum(len(p) for _,p in phr);cum=0;bounds=[]
for si,p in phr:
    bounds.append(t0+(t1-t0)*cum/tot);cum+=len(p)
bounds.append(t1)
sn=[bounds[0]]+[snap(b,0.9) for b in bounds[1:-1]]
for i in range(1,len(sn)):
    if sn[i]<=sn[i-1]+.8: sn[i]=sn[i-1]+.8
sn.append(t1)
LEAD=.6;TAIL=2.2
scenes=[]
for si in range(6):
    ids=[i for i,(s,_) in enumerate(phr) if s==si]
    a=sn[ids[0]];b=sn[ids[-1]+1]
    caps=[[round(sn[i]+LEAD-(a+LEAD),2),phr[i][1].replace('RAG','RAG').replace("'",'')] for i in ids]
    scenes.append({'a':round(a+LEAD if si else 0,2),'b':round(b+LEAD if si<5 else t1+LEAD+TAIL,2),'caps':[[round(sn[i]+LEAD,2),phr[i][1]] for i in ids]})
json.dump({'total':round(t1+LEAD+TAIL,2),'scenes':scenes},open(f'plan{ch}.json','w'),indent=1)
print(ch,dur,t0,t1,[ (s['a'],s['b']) for s in scenes])
