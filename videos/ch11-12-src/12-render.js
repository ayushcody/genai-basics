const p=require('puppeteer-core');const {spawn}=require('child_process');const fs=require('fs');
const [ch,port,budget]=[process.argv[2],process.argv[3],+process.argv[4]];const FPS=15;
(async()=>{
const srv=spawn('python3',['-m','http.server',port],{stdio:'ignore'});await new Promise(r=>setTimeout(r,800));
const b=await p.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:960,height:540});
await pg.goto(`http://localhost:${port}/index.html`);await pg.waitForFunction('window.ready',{timeout:30000});
const T=JSON.parse(fs.readFileSync('timing.json'))[ch];const N=Math.ceil(T.dur*FPS);fs.mkdirSync('f'+ch,{recursive:true});
const t0=Date.now();let done=0;
for(let i=0;i<N;i++){const base=`f${ch}/${String(i).padStart(5,'0')}`;const f=base+'.jpg';if(fs.existsSync(f)||fs.existsSync(base+'.png'))continue;if(Date.now()-t0>budget)break;
 await pg.evaluate((ch,t)=>window.draw(ch,t),ch,i/FPS);const buf=await pg.screenshot({type:'jpeg',quality:92});fs.writeFileSync(f,buf);done++;}
console.log(ch,'done this run',done,'total',fs.readdirSync('f'+ch).length,'/',N);
await b.close();srv.kill();})();
