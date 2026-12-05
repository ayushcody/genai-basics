#!/bin/bash
# usage: rr.sh CH [seconds]   renders /tmp/vidCH/fr resumably at 15 fps; rerun until it prints done
ch=$1
(python3 -m http.server 8765 --directory /tmp/sb3 >/dev/null 2>&1 & echo $! > /tmp/sb3/pid)
sleep 1
OUT=/tmp/vid$ch/fr DUR=/tmp/vid$ch/dur.json CAPS=/tmp/vid$ch/caps.json PAGE=anim$ch.html LIM=${2:-100} node /tmp/sb3/render.mjs ${FPS:-15}
kill $(cat /tmp/sb3/pid)
