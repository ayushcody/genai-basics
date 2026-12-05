#!/bin/bash
cd /tmp/c56
(python3 -m http.server 8766 >srv.log 2>&1 & echo $! >pid; sleep 1
timeout 108 node render.mjs $1 15 1 0 2>&1 | tail -2
kill $(cat pid))
echo frames: $(ls fr$1 | wc -l) of $(node -e "console.log(Math.round(JSON.parse(require('fs').readFileSync('plan$1.json')).total*15))")
