#!/bin/bash
cd /tmp/c56; ch=$1
T=$(node -e "console.log(JSON.parse(require('fs').readFileSync('plan$ch.json')).total)")
ffmpeg -loglevel error -y -framerate 15 -i fr$ch/f%05d.jpg -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p v$ch.mp4
ffmpeg -loglevel error -y -i vo$ch.wav -filter_complex "[0:a]adelay=600|600,apad=whole_dur=$T,aresample=48000,volume=1.5[vo];aevalsrc='0.5*sin(2*PI*55*t)+0.3*sin(2*PI*82.5*t)*(0.6+0.4*sin(2*PI*0.1*t))+0.15*sin(2*PI*220*t)*exp(-6*mod(t,0.5))':s=48000:d=$T,lowpass=f=900,volume=0.07[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0,afade=t=in:d=0.5,afade=t=out:st=$(python3 -c "print($T-1.5)"):d=1.5,alimiter=limit=0.89[o]" -map "[o]" -c:a aac -b:a 192k a$ch.m4a
ffmpeg -loglevel error -y -i v$ch.mp4 -i a$ch.m4a -c copy -shortest master$ch.mp4
ffmpeg -loglevel error -y -i master$ch.mp4 -c:v libx264 -crf 27 -preset medium -vf scale=960:-2 -c:a aac -b:a 96k -movflags +faststart wa$ch.mp4
ffmpeg -hide_banner -i master$ch.mp4 -af volumedetect -f null - 2>&1 | grep -E 'mean_vol|max_vol'
ls -la master$ch.mp4 wa$ch.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 master$ch.mp4
for t in 5 20 35 50 65 80; do ffmpeg -loglevel error -y -ss $t -i wa$ch.mp4 -frames:v 1 c$t.png; done
ffmpeg -loglevel error -y -i c5.png -i c20.png -i c35.png -i c50.png -i c65.png -i c80.png -filter_complex "[0][1][2]hstack=3[a];[3][4][5]hstack=3[b];[a][b]vstack" chk$ch.png
