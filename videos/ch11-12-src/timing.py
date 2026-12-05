import json,re,wave,struct,math,sys
N=json.load(open('narr.json'))
out={}
for ch in ['11','12']:
    w=wave.open(f'voice{ch}.wav');sr=w.getframerate();raw=w.readframes(w.getnframes());n=len(raw)//2
    s=struct.unpack('<%dh'%n,raw);dur=n/sr
    hop=int(sr*0.02);env=[math.sqrt(sum(x*x for x in s[i:i+hop])/hop) for i in range(0,n-hop,hop)]
    # sentences
    sents=[];sc=[]
    for si,p in enumerate(N[ch]):
        for x in re.split(r'(?<=[.?!])\s+',p):
            sents.append(x);sc.append(si)
    tot=sum(len(x)+1 for x in sents);lead=0.15;tail=0.1
    # find true speech start/end
    thr=max(env)*0.02
    st=next(i for i,e in enumerate(env) if e>thr)*0.02
    en=(len(env)-next(i for i,e in enumerate(reversed(env)) if e>thr))*0.02
    cum=0;b=[st]
    for x in sents[:-1]:
        cum+=len(x)+1;est=st+(en-st)*cum/tot
        lo=int(max(b[-1]+0.5,(est-2.0))/0.02);hi=int(min(dur,est+2.0)/0.02)
        k=min(range(lo,hi),key=lambda i:sum(env[max(0,i-3):i+4])+0.0*abs(i*0.02-est))
        b.append(k*0.02+0.01)
    b.append(en)
    caps=[{'t0':b[i],'t1':b[i+1],'text':sents[i],'scene':sc[i]} for i in range(len(sents))]
    scenes=[]
    for k in range(6):
        cs=[c for c in caps if c['scene']==k];scenes.append([cs[0]['t0'] if k else 0,cs[-1]['t1']])
    for k in range(5):
        m=(scenes[k][1]+scenes[k+1][0])/2;scenes[k][1]=scenes[k+1][0]=m
    scenes[5][1]=dur+0.4
    out[ch]={'dur':dur+0.4,'scenes':scenes,'caps':caps}
    print(ch,dur,[round(a,1) for a,_ in scenes])
json.dump(out,open('timing.json','w'))
