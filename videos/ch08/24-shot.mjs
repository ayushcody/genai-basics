import puppeteer from 'puppeteer-core';import fs from 'fs';
const ch=+process.argv[2];const list=process.argv.slice(3).map(x=>x.split(':').map(Number));
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--window-size=1280,720']});
const p=await b.newPage();await p.setViewport({width:1280,height:720});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log('CON',m.text())});
await p.goto('http://localhost:8766/anim.html');await p.waitForFunction('window.ready',{timeout:20000}).catch(e=>console.log('notready'));
fs.mkdirSync('/tmp/w/k',{recursive:true});
for(const [s,t] of list){await p.evaluate((ch,s,t)=>window.draw(ch,s,t,''),ch,s,t);await p.screenshot({path:`/tmp/w/k/c${ch}_s${s}_${t*100}.png`});}
await b.close();
