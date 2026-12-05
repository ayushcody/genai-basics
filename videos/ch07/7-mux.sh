#!/bin/bash
c=$1; name=$2
ffmpeg -y -loglevel error -framerate 20 -i /tmp/w/fr$c/f%05d.jpg -i /tmp/w/vo$c.wav -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest "/tmp/w/$name.mp4"
ls -la "/tmp/w/$name.mp4"
