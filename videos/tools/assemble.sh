#!/bin/bash
# usage: assemble.sh CH  -> /tmp/vidCH/hq.mp4 (1280x720) and wa.mp4 (960px, faststart)
ch=$1;d=/tmp/vid$ch;FPS=15
cd $d
python3 - <<PY
import json
D=json.load(open('dur.json'));n=len(D)
f=['ffmpeg -y']
for i in range(n):
    f.append(f"-i vo{i+1}.wav")
parts=[]
for i,x in enumerate(D):
    parts.append(f"[{i}:a]adelay=600|600,apad=pad_dur=0.6[a{i}]")
cat=''.join(f"[a{i}]" for i in range(n))+f"concat=n={n}:v=0:a=1[v]"
tot=sum(D)+1.2*n
bed=f"sine=frequency=110:duration={tot}"
open('fc.txt','w').write(';'.join(parts+[cat]))
open('tot.txt','w').write(str(tot))
PY
ffmpeg -y $(for i in 1 2 3 4 5 6; do echo -n "-i vo$i.wav "; done) -filter_complex_script fc.txt -map "[v]" voice.wav 2>&1 | tail -1
tot=$(cat tot.txt)
ffmpeg -y -i voice.wav -f lavfi -i "aevalsrc='0.5*sin(2*PI*110*t)*pow(sin(2*PI*0.5*t),2)+0.3*sin(2*PI*220*t)*pow(sin(2*PI*0.25*t),2)':d=$tot" -filter_complex "[1:a]volume=0.07[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[o]" -map "[o]" -c:a aac -b:a 160k audio.m4a 2>&1 | tail -1
rm -f list.txt; for s in 1 2 3 4 5 6; do ls fr/s${s}_*.jpg | sort | sed "s/^/file '\/tmp\/vid$ch\//" | sed "s/$/'/" ; done > list.txt
ffmpeg -y -r $FPS -f concat -safe 0 -i list.txt -i audio.m4a -c:v libx264 -crf 21 -pix_fmt yuv420p -r $FPS -c:a copy -shortest -movflags +faststart hq.mp4 2>&1 | tail -1
ffmpeg -y -i hq.mp4 -vf scale=960:-2 -c:v libx264 -crf 27 -c:a aac -b:a 96k -movflags +faststart wa.mp4 2>&1 | tail -1
ls -la hq.mp4 wa.mp4
