head=open('/tmp/w/head.html').read()
head=head.replace("function tex(","function tex0(",1)
head=head.replace("x.font=`bold ${fs}px Helvetica,Arial`;","x.font=`bold ${fs}px Helvetica,Arial`;while(x.measureText(txt).width>w*0.92&&fs>12){fs-=2;x.font=`bold ${fs}px Helvetica,Arial`;}")
head=head.replace("const q=new URLSearchParams(location.search);const n=+q.get('s'),t=+q.get('t');","let n=0,t=0;const _tc=new Map();function tex(...a){const k=a.join('|');if(!_tc.has(k)){const x=tex0(...a);x.userData={keep:1};_tc.set(k,x)}return _tc.get(k)}")
scenes=open('/tmp/w/scenes.js').read()
out=head+scenes
open('/tmp/w/anim.html','w').write(out)
