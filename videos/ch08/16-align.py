import re,json,subprocess,sys
sys.path.insert(0,'/tmp/w');import scripts
ch=sys.argv[1];S=getattr(scripts,'CH'+ch);f=f"/tmp/w/vo{ch}.wav"
tot=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
o=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","silencedetect=noise=-36dB:d=0.3","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",o)];en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",o)]
mids=[(a+b)/2 for a,b in zip(st,en) if b-a>=0.3 and a>1]
L=[len(x) for x in S];cum=0;b=[0.0]
for l in L[:-1]:
    cum+=l;p=tot*cum/sum(L)
    c=min(mids,key=lambda m:abs(m-p)) if mids else p
    b.append(c if abs(c-p)<6 else p)
b.append(tot)
dur=[round(b[i+1]-b[i],2) for i in range(len(S))];dur[0]+=0.0
caps=[]
for s,d in zip(S,dur):
    ph=[x.strip() for x in re.split(r'(?<=[.:])\s+',s) if x.strip()];tt=sum(len(x) for x in ph);t=0;c=[]
    for x in ph:
        c.append([round(t,2),re.sub(r'(?<=\b[A-Z]) (?=[A-Z]\b)','',x)]);t+=d*len(x)/tt
    caps.append(c)
json.dump({'dur':dur,'caps':caps,'tot':tot},open(f'/tmp/w/tm{ch}.json','w'));print(ch,tot,dur,[round(m,1) for m in mids])
