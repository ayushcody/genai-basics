import json,sys,subprocess,re,os
ch=sys.argv[1];P=json.load(open(f'plan{ch}.json'));FPS=15
out=subprocess.run(['ffmpeg','-hide_banner','-i',f'vo{ch}.wav','-af','silencedetect=n=-30dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',out)];en=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',out)]
mids=[(a+b)/2+0.6 for a,b in zip(st,en)]
sc=P['scenes'];b=[s['end'] for s in sc[:-1]];nb=[]
for x in b:
    c=[m for m in mids if abs(m-x)<2.5]; nb.append(min(c,key=lambda m:abs(m-x)) if c else x)
print(b,nb)
bounds=[0]+nb+[P['total']]
# per-scene frame ranges in rendered frames
files=[];
for i,s in enumerate(sc):
    f0=int(round(s['start']*FPS));f1=int(round(s['end']*FPS)) if i<len(sc)-1 else int(P['total']*FPS)
    n=f1-f0;d=bounds[i+1]-bounds[i]
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate',str(n/d),'-start_number',str(f0),'-i',f'fr{ch}/f%05d.jpg','-vf','fps=30','-t',f'{d:.3f}','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p',f'sc{ch}_{i}.mp4'],check=True)
    files.append(f"file sc{ch}_{i}.mp4")
open(f'list{ch}.txt','w').write("\n".join(files))
tot=P['total']
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'vo{ch}.wav','-af',f'adelay=600|600,apad=whole_dur={tot},aresample=48000,volume=1.2,alimiter=limit=0.9','-c:a','aac','-b:a','192k',f'voice{ch}.m4a'],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',f'list{ch}.txt','-i',f'voice{ch}.m4a','-c:v','copy','-c:a','copy','-shortest','-movflags','+faststart',f'GenAI_Basics_Ch{int(ch):02d}.mp4'],check=True)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',f'GenAI_Basics_Ch{int(ch):02d}.mp4']).decode())
