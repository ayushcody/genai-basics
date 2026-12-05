import puppeteer from 'puppeteer-core';import fs from 'fs';
const ch=+process.argv[2],FPS=20,LIM=+(process.env.LIM||100);
const T=JSON.parse(fs.readFileSync(`/tmp/w/tm${ch}.json`));const D=T.dur.slice();D[5]+=1.0;
const dir=`/tmp/w/fr${ch}`;fs.mkdirSync(dir,{recursive:true});
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--window-size=1280,720']});
const p=await b.newPage();await p.setViewport({width:1280,height:720});
await p.goto('http://localhost:8766/anim.html');await p.waitForFunction('window.ready');
const t0=Date.now();let g=0,done=true;
outer:for(let s=1;s<=6;s++){const N=Math.round(D[s-1]*FPS);
 for(let f=0;f<N;f++){const fn=`${dir}/f${String(g++).padStart(5,'0')}.jpg`;if(fs.existsSync(fn))continue;
  if((Date.now()-t0)/1000>LIM){done=false;break outer;}
  const sec=f/FPS-0.3;let cap='';for(const c of T.caps[s-1]){if(sec>=c[0])cap=c[1];}
  await p.evaluate((ch,s,t,c)=>window.draw(ch,s,t,c),ch,s,f/(N-1),cap);
  await p.screenshot({path:fn,type:'jpeg',quality:90});}}
console.log(done?'DONE':'more',g,(Date.now()-t0)/1000);await b.close();
