import puppeteer from 'puppeteer-core';import fs from 'fs';
const ch=process.argv[2],FPS=15,from=+process.argv[3],to=+process.argv[4];
const P=JSON.parse(fs.readFileSync(`plan${ch}.json`)); // {scenes:[{n,start,end,caps:[[t,text]]}]}
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--window-size=1280,720']});
const p=await b.newPage();await p.setViewport({width:1280,height:720});
await p.goto('http://localhost:8766/anim.html');await p.waitForFunction('window.ready');
fs.mkdirSync(`fr${ch}`,{recursive:true});const t0=Date.now();
const total=Math.ceil(P.total*FPS);
for(let f=from;f<Math.min(to,total);f++){const fn=`fr${ch}/f${String(f).padStart(5,'0')}.jpg`;if(fs.existsSync(fn))continue;
 if((Date.now()-t0)>95000){console.log('stop at',f);break;}
 const sec=f/FPS;let sc=P.scenes.find(s=>sec>=s.start&&sec<s.end)||P.scenes[P.scenes.length-1];
 const t=cl((sec-sc.start)/(sc.end-sc.start));let cap='';for(const c of sc.caps)if(sec>=c[0])cap=c[1];
 await p.evaluate((ch,n,t,c)=>window.draw(ch,n,t,c),ch,sc.n,t,cap);
 await p.screenshot({path:fn,type:'jpeg',quality:90});}
function cl(x){return Math.min(1,Math.max(0,x))}
console.log('done',(Date.now()-t0)/1000);await b.close();
