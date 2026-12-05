import json,sys,re,subprocess
ch=sys.argv[1];S=json.load(open(f's{ch}.json'))
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo{ch}.wav']))
LEAD=0.6; tot=d+LEAD+1.5
w=[len(s) for s in S];W=sum(w);t=LEAD;scenes=[]
for i,s in enumerate(S):
    dur=d*w[i]/W; st=t if i else 0; en=t+dur if i<len(S)-1 else tot
    sents=re.split(r'(?<=[.?!])\s+',s);ws=[len(x) for x in sents];c=t;caps=[]
    for x,l in zip(sents,ws):
        caps.append([c,x]);c+=dur*l/sum(ws)
    scenes.append({'n':i+1,'start':st,'end':en,'caps':caps});t+=dur
json.dump({'total':tot,'scenes':scenes},open(f'plan{ch}.json','w'));print(tot)
