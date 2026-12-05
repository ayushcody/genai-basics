import puppeteer from 'puppeteer-core';import fs from 'fs';
const ch=process.argv[2],FPS=+process.argv[3]||15,step=+process.argv[4]||1,off=+process.argv[5]||0,only=process.argv[6]?+process.argv[6]:0;
const P=JSON.parse(fs.readFileSync(`/tmp/c56/plan${ch}.json`));const dir=`/tmp/c56/fr${ch}`;fs.mkdirSync(dir,{recursive:true});
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--window-size=1280,720']});
const p=await b.newPage();await p.setViewport({width:1280,height:720});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8766/anim.html');await p.waitForFunction('window.ready');
const N=Math.round(P.total*FPS);let cnt=0;const t0=Date.now();
for(let f=off;f<N;f+=step){const sec=f/FPS;let si=P.scenes.findIndex(s=>sec>=s.a&&sec<s.b);if(si<0)si=5;if(only&&si+1!=only)continue;
 const fn=`${dir}/f${String(f).padStart(5,'0')}.jpg`;if(fs.existsSync(fn))continue;
 const S=P.scenes[si];const t=Math.min(1,Math.max(0,(sec-S.a)/(S.b-S.a)));let cap='';for(const c of S.caps){if(sec>=c[0])cap=c[1];}
 await p.evaluate((ch,n,t,c)=>window.draw(ch,n,t,c),ch,si+1,t,cap);
 await p.screenshot({path:fn,type:'jpeg',quality:92});cnt++;}
console.log('done',cnt,(Date.now()-t0)/1000);await b.close();
