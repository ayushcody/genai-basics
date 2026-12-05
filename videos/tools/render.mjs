// usage: OUT=dir DUR=dur.json CAPS=caps.json PAGE=anim3.html LIM=100 node render.mjs fps
// Resumable frame renderer (puppeteer + swiftshader). Serve this folder first: python3 -m http.server 8765
import puppeteer from 'puppeteer-core';import fs from 'fs';
const out=process.env.OUT;fs.mkdirSync(out,{recursive:true});
const D=JSON.parse(fs.readFileSync(process.env.DUR));
const CAP=JSON.parse(fs.readFileSync(process.env.CAPS));
const FPS=+process.argv[2]||15;
const page=process.env.PAGE;
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--window-size=1280,720']});
const p=await b.newPage();await p.setViewport({width:1280,height:720});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/'+page);await p.waitForFunction('window.ready');
const t0=Date.now();
for(let s=1;s<=6;s++){const N=Math.round((D[s-1]+1.2)*FPS);
 for(let f=0;f<N;f++){const fn=`${out}/s${s}_${String(f).padStart(4,'0')}.jpg`;if(fs.existsSync(fn))continue;if((Date.now()-t0)/1000>+(process.env.LIM||95)){await b.close();console.log('limit');process.exit(0);}
  const t=f/(N-1);const sec=f/FPS-0.6;let cap='';for(const c of CAP[s-1]){if(sec>=c[0])cap=c[1];}
  await p.evaluate((s,t,c)=>window.draw(s,t,c),s,t,cap);await p.screenshot({path:fn,type:'jpeg',quality:92});}}
console.log('done');await b.close();
