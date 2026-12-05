# usage: python3 build.py CH scenes.js  -> animCH.html (scene bodies spliced into head.html)
import sys
h=open('/tmp/sb3/head.html').read();ch=sys.argv[1];sc=open(sys.argv[2]).read()
open(f'/tmp/sb3/anim{ch}.html','w').write(h.replace('/*SCENES*/',sc).replace('/*CH*/',ch))
