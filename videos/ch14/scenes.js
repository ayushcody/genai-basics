const base=sc.children.slice();
const G=new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.22,roughness:0,metalness:0});
const GR=new T.MeshPhysicalMaterial({color:0xE8261A,transparent:true,opacity:.28,roughness:0,metalness:0});
const B=(w,h,d,m,x=0,y=0,z=0)=>A(new T.Mesh(new T.BoxGeometry(w,h,d),m),x,y,z);
const lab=(s,x,y,z,w=3,col='#141414',fg='#fff',fs=80,h=.8)=>A(chip(s,w,h,.3,col,fg,fs),x,y,z);
const cl=u=>Math.min(1,Math.max(0,u));
const rr=x=>{const v=Math.sin(x)*43758.5453;return v-Math.floor(v)};
const CHN=window.CHN||7;
function scene(ch,s,tt){
 n=s;t=tt;let tag='';
 if(ch==7){
 if(n==1){tag='FOUR FAMILIES';
  B(8,.5,6,ink,0,.25,0);B(7.6,.3,5.6,wh,0,.65,0);B(.3,.8,6,red,-4.1,.5,0);
  const gl=lab('GLOSSARY',0,.9,0,5,'#141414','#fff',110,1.2);gl.rotation.x=-Math.PI/2;
  const F=[['MODEL','#E8261A'],['STEERING','#141414'],['RETRIEVAL','#555555'],['AGENTS + SAFETY','#E8261A']];
  const W=[['token','window','temp','top-p','cutoff','inference'],['system','zero-shot','few-shot','CoT','fine-tune','RLHF'],['embedding','chunk','vector DB','hybrid','rerank','RAG'],['tool use','agent','eval','golden set','hallucinate','injection','jailbreak','judge']];
  let idx=0;
  W.forEach((ws,l)=>{const lx=-12+l*8;
   B(7,.15,3.4,M(0x2a2a2a),lx,.08,-6);
   const h=u=>cl(t*2.4-l*.35);
   lab(F[l][0],lx,11.2,-6,5.8,F[l][1],'#fff',80,1.1).scale.setScalar(.6+.4*e(h()));
   ws.forEach((w,j)=>{const u=cl(t*2.6-idx*.075);idx++;const tx=lx,ty=.6+j*.95,tz=-6;
    const px=lerp(0,tx,e(u)),pz=lerp(0,tz,e(u)),py=lerp(1.2,ty,e(u))+Math.sin(Math.PI*u)*5;
    const c=A(chip(w,3,.75,.7,l%2?'#f7f5ef':(l==0?'#E8261A':'#141414'),l%2?'#141414':'#fff',w.length>9?62:80),px,py,pz);c.rotation.y=(1-e(u))*2.5;});});
  cam.position.set(lerp(-6,6,e(t)),lerp(8,10,e(t)),26);cam.lookAt(0,4.2,-2);}
 if(n==2){tag='MODEL BASICS';
  const gb=B(10,5.2,5,G,-2,2.8,0);gb.castShadow=false;
  B(10.4,.25,5.4,steel,-2,.15,0);
  const k=Math.floor(cl(t*1.6)*14);
  for(let i=0;i<k;i++)A(chip(['The','cat','sat','on','a','mat','and','then','it','ran','far','away','from','us'][i],1.7,.7,.7,i%4==0?'#E8261A':'#141414','#fff',90),-5.5+(i%5)*2.1,.8+Math.floor(i/5)*1.2,Math.sin(i*2)*1.2);
  const u=(t*5)%1;A(chip('token',1.7,.7,.7,'#E8261A','#fff',90),lerp(-14,-8,u),lerp(3,2.6,u)+Math.sin(u*6)*.3,0);
  lab('TOKEN',-11,5.2,0,2.6,'#E8261A');lab('CONTEXT WINDOW',-2,6.6,0,6.5,'#141414','#fff',70,1);
  B(.5,8,6,red,-14.5,4,0);lab('CUTOFF',-14.5,8.8,0,3,'#E8261A');
  const tr=A(new T.Mesh(new T.ConeGeometry(1.1,2,3),ink),-2,9.2+Math.sin(t*8)*.2,0);tr.rotation.z=-Math.PI/2;lab('INFERENCE',-2,10.9,0,4.2,'#141414','#fff',70,.9);
  const kb=A(new T.Mesh(new T.CylinderGeometry(1.4,1.5,1.2,48),ink),9,.7,3);kb.rotation.y=t*4;
  for(let i=0;i<24;i++){const a=i/24*Math.PI*2;const rb=B(.1,1.3,.3,steel,9+Math.cos(a)*1.45,.7,3+Math.sin(a)*1.45);rb.rotation.y=-a;}
  B(.25,1.3,1.1,red,9+Math.cos(t*4)*.9,1.5,3+Math.sin(-t*4)*.9);
  lab('TEMPERATURE',9,3.2,3,5,'#141414','#fff',66,.9);
  const hs=[[3,1.2,.6,.4],[1.5,1.5,1.5,1.5]].map(a=>a);
  [0,1,2,3].forEach(i=>{const h=lerp(hs[0][i],hs[1][i],e(cl(t*1.6)));B(1,h,1,i==0?red:ink,6.2+i*1.5,h/2,-1.5)});
  lab('TOP-P',9,5.4,-1.5,2.4,'#555555');
  cam.position.set(lerp(-10,4,e(t)),lerp(4,9,e(t)),lerp(26,24,e(t)));cam.lookAt(-2,3.8,0);}
 if(n==3){tag='STEERING';
  B(26,.5,1.1,red,0,9,-3);[-12,12].forEach(x=>B(.4,9,.4,steel,x,4.5,-3));lab('SYSTEM PROMPT',-8,10.2,-3,6,'#E8261A','#fff',70,1);
  [[2,'ZERO-SHOT',false],[6.5,'FEW-SHOT',true]].forEach(([z,nm,few])=>{B(26,.2,2.6,M(0x2a2a2a),0,.1,z);lab(nm,-14,1.4,z,3.8,few?'#E8261A':'#141414','#fff',66,.9);
   if(few)for(let i=0;i<3;i++){A(chip('in',1.2,.7,.8,'#f7f5ef','#141414',90),-9+i*2.9,.6,z);A(chip('out',1.2,.7,.8,'#E8261A','#fff',80),-7.7+i*2.9,.6,z);}
   const u=(t*1.2)%1;A(chip('ASK',1.5,.7,.8,'#141414','#fff',90),lerp(-9,3,u)+(few?3:0)*0-(few?-1:0),.6,z);
   const oc=A(chip('ANSWER',2.2,.8,.9,few?'#E8261A':'#777','#fff',70),lerp(6,12,e(u)),.65+(few?0:Math.abs(Math.sin(u*14))*1.2),z);oc.rotation.y=few?0:Math.sin(u*10)*.6;});
  // chain of thought stairs
  for(let i=0;i<5;i++)B(2.6,.9+i*.9,3,i==4?red:ink,-12+i*2.7,(.9+i*.9)/2,-7.5);
  const sb=cl(t*1.4);A(new T.Mesh(new T.SphereGeometry(.5,24,16),wh),-12+sb*10.8,(.9+Math.floor(sb*4.99)*.9)+1.0+Math.abs(Math.sin(sb*30))*.3,-7.5);lab('CHAIN OF THOUGHT',-6,6.7,-7.5,6.6,'#141414','#fff',60,.9);
  // fine tune dial
  const dl=A(new T.Mesh(new T.TorusGeometry(2.2,.35,24,64),steel),9,3,-7.5);B(.2,2,.3,red,9+Math.sin(t*5)*.8,3.9,-7.2).rotation.z=-Math.sin(t*5)*.4;lab('FINE-TUNING',9,6.2,-7.5,4.8,'#E8261A','#fff',70,.9);
  const a=lab('A',13.6,1.5,-7.5,1.2,'#555','#fff',100),b=lab('B',15.4,1.5+e(t)*1.3,-7.5,1.2,'#E8261A','#fff',100);lab('RLHF',14.5,4.4,-7.5,2.6,'#141414');
  cam.position.set(lerp(-6,10,e(t)),lerp(10,12,e(t)),lerp(26,23,e(t)));cam.lookAt(1,3.4,-1);}
 if(n==4){tag='RETRIEVAL + RAG';
  B(5,.3,7,wh,-13,.15,0);lab('DOCUMENT',-13,.6,4.3,4,'#141414','#fff',70,.8);
  for(let i=0;i<6;i++){const u=cl(t*2-i*.1);A(chip('chunk',2,.8,2.2,i==2||i==4?'#E8261A':'#f7f5ef',i==2||i==4?'#fff':'#141414',80),lerp(-13,-9.5,e(u)),.8+i*.0+Math.sin(u*3)*0,lerp(-3+i*1.1-3,-3.2+i*1.5,e(u)));}
  const cc=[[0xE8261A,[2,5,-2]],[0x141414,[6,3,-4]],[0x777777,[5,7,0]]];
  cc.forEach(([c,p],ci)=>{for(let i=0;i<14;i++){const sp=A(new T.Mesh(new T.SphereGeometry(.28,16,12),M(c)),p[0]+(rr(i+ci*9)-.5)*3.4,p[1]+(rr(i+ci*4+2)-.5)*3.2,p[2]+(rr(i+ci*7+1)-.5)*3.4);}});
  const q=A(new T.Mesh(new T.SphereGeometry(.5,24,18),wh),lerp(-3,2.3,e(cl(t*1.5))),lerp(2,5,e(cl(t*1.5))),lerp(4,-2,e(cl(t*1.5))));
  tube([[q.position.x,q.position.y,q.position.z],[2,5,-2]],red,.05);
  lab('EMBEDDING SPACE',4,9.8,-3,6.5,'#141414','#fff',66,.9);lab('QUERY',-3,1.2,4.6,2.4,'#555','#fff',80,.7);
  const dbp=new T.CylinderGeometry(2,2,.9,40);[0,1,2].forEach(i=>A(new T.Mesh(dbp,i==1?red:ink),4,.5+i*1.1-.0,-8));lab('VECTOR DB',4,3.8,-8,4,'#141414','#fff',70,.8);
  const hs=[.5,.9,.7,.3];const order=t>.55?[1,2,0,3]:[0,1,2,3];const ord=[0,1,2,3].map(i=>{const tgt=order.indexOf(i);const cur=i;return lerp(cur,tgt,e(cl((t-.55)*4)))});
  hs.forEach((h,i)=>B(1.2,h*5,1.2,i==1?red:ink,10+ord[i]*1.9,h*2.5,2));lab('RERANK',12.8,4.5,2,3.4,'#141414','#fff',70,.8);lab('HYBRID',12.8,5.6,2,3.4,'#555','#fff',70,.8);
  const pr=lab('PROMPT + CHUNKS',13,8.5,-5,7,'#E8261A','#fff',64,1.1);pr.position.y+=Math.sin(t*6)*.15;lab('RAG',13,10,-5,2.4,'#141414','#fff',100,1);
  cam.position.set(lerp(-6,8,e(t)),lerp(8,13,e(t)),lerp(28,24,e(t)));cam.lookAt(1,4,-1);}
 if(n==5){tag='AGENTS + SAFETY';
  const tr=A(new T.Mesh(new T.TorusGeometry(4.2,.22,16,90),steel),-8,2.6,0);tr.rotation.x=Math.PI/2;
  const a=t*Math.PI*4;A(new T.Mesh(new T.SphereGeometry(.8,32,24),red),-8+Math.cos(a)*4.2,2.9,Math.sin(a)*4.2);
  ['TOOL','TOOL','TOOL'].forEach((w,i)=>{const aa=i/3*Math.PI*2+.6;lab(w+' USE'.slice(0,i==0?4:0),-8+Math.cos(aa)*4.2,1,Math.sin(aa)*4.2,2.6,'#141414','#fff',70,.7)});
  lab('AGENT LOOP',-8,6.2,0,5.4,'#E8261A','#fff',70,1);lab('FUNCTION CALLING',-8,.3,6.5,6,'#141414','#fff',60,.8);
  const sh=B(8,5,5,GR,7,2.8,-2);sh.castShadow=false;lab('PROMPT',7,2,-2,3.2,'#141414','#fff',80,1);
  ['INJECTION','JAILBREAK'].forEach((w,i)=>{const u=(t*1.6+i*.5)%1;const bx=15-u*5.5;A(chip(w,3.2,.8,.8,'#E8261A','#fff',66),bx+(u>.8?(u-.8)*8:0),3.5+i*1.6+Math.sin(u*12)*.3,-2+i*.3);});
  lab('HALLUCINATION',9,8.2,-2,6,'#555','#fff',58,.8).rotation.z=Math.sin(t*14)*.04;
  for(let i=0;i<5;i++)A(chip('golden',1.5,.5,1,'#f7f5ef','#141414',80),-6+i*1.2,.3+i*.0,-9).position.y=.3+i*.55;
  lab('GOLDEN SET',-4,3.5,-9,4,'#141414','#fff',66,.8);
  B(3.4,.25,3.4,steel,2,.15,-9);const pass=cl(t*1.5);B(1.2,pass*4,1.2,red,1,pass*2,-9);B(1.2,1.5,1.2,ink,2.4,.75,-9);lab('EVAL',1.7,5.4,-9,2.4,'#E8261A','#fff',90,.9);lab('LLM JUDGE',9,.3,-9,4.4,'#141414','#fff',60,.8);
  cam.position.set(lerp(-8,8,e(t)),lerp(8,12,e(t)),lerp(26,23,e(t)));cam.lookAt(1,3,-2);}
 if(n==6){tag='READ, THEN BUILD';
  [0,1,2].forEach(r=>{B(18,.3,2.8,M(0x2a2a2a),-4,1.2+r*3.4,-3)});B(.4,11,2.8,steel,-13,5.2,-3);B(.4,11,2.8,steel,5,5.2,-3);
  const cols=['#E8261A','#141414','#555555','#f7f5ef'];
  for(let r=0;r<3;r++)for(let i=0;i<10;i++){const h=2+rr(i+r*13)*.9;const out=(r==1&&i==4)?e(cl(t*1.6))*5:0;const bk=B(1.2,h,2.2,M([0xE8261A,0x141414,0x555555,0xb8bcc2][(i+r)%4],{roughness:.5}),-12+i*1.7,1.35+r*3.4+h/2,-3+out);if(out>0)bk.rotation.y=out*.1;}
  lab('DOCS',-10,10.2,-1.8,2.6,'#141414');lab('COURSES',-5.5,10.2,-1.8,3.4,'#555');lab('PAPERS',-1.2,10.2,-1.8,3,'#141414');lab('TOOLS',2.8,10.2,-1.8,2.6,'#555');
  const k=Math.floor(cl(t*1.5)*8);for(let i=0;i<k;i++){const c=B(1.6,1.6,1.6,i==k-1?red:ink,11+(i%3)*1.9,.8+Math.floor(i/3)*1.7,Math.sin(i)*.4);c.rotation.y=i*.2;}
  lab('BUILD SOMETHING SMALL',13,6.4,0,7,'#E8261A','#fff',56,1);
  cam.position.set(lerp(-8,6,e(t)),lerp(7,9,e(t)),lerp(25,23,e(t)));cam.lookAt(1,4.8,-2);}
 }
 if(ch==8){
 if(n==1){tag='NOV 2026 FLAGSHIPS';
  [['FABLE 5.2','NOV 9',-8,6.2],['CARBON','NOV 10',0,7.2],['ASTRA','NOV 17',8,6.6]].forEach(([nm,d,x,h],i)=>{const u=cl(t*2-i*.25);const hh=Math.max(.2,h*e(u));B(5,hh,3.4,i==1?red:ink,x,hh/2,0);if(u>.5)lab(nm,x,hh*.55,1.8,4.4,i==1?'#E8261A':'#141414','#fff',70,1);lab(d,x,.4,4.2,2.6,'#f7f5ef','#141414',90,.8);if(u>.8)lab(['1M CONTEXT','GOOGLE','OPENAI'][i],x,hh+.9,0,4,'#555','#fff',60,.7)});
  for(let i=0;i<18;i++){const hh=.8+rr(i)*3;B(1.6,hh,1.6,M(0xb8bcc2,{roughness:.6}),-16+i*1.9,hh/2,-7-rr(i+3)*3);}
  lab('10 DAYS',0,10.2,0,4.4,'#141414','#fff',90,1.1);
  cam.position.set(lerp(-12,10,e(t)),lerp(5,8,e(t)),lerp(24,22,e(t)));cam.lookAt(0,3.4,0);}
 if(n==2){tag='SAME PRICE, SAME TIER';
  [['FABLE 5.2',-9],['ASTRA',-1]].forEach(([nm,x])=>{const hin=cl(t*1.8),hout=cl(t*1.8-.15);B(2,1.6*e(hin)+.05,2,ink,x-1.3,.8*e(hin)+.03,0);B(2,8*e(hout)+.05,2,red,x+1.3,4*e(hout)+.03,0);lab('$8 IN',x-1.3,2.6,2,2.2,'#141414','#fff',80,.7);lab('$40 OUT',x+1.3,8.9,0,2.6,'#E8261A','#fff',80,.7);lab(nm,x,-.0+.4,3.6,4,'#f7f5ef','#141414',80,.8)});
  const d=e(cl((t-.5)*3));const ih=lerp(2,4,d);B(2.6,ih,2.6,M(0x555555),10,ih/2,0);lab('CARBON INTRO',10,ih+1,0,4.6,'#555','#fff',62,.8);lab('$2 TO $4, DEC 1',10,ih+2,0,3.6,'#E8261A','#fff',80,.8);
  lab('PER MILLION TOKENS',-5,11,-1,8,'#141414','#fff',60,1);
  cam.position.set(lerp(-6,6,e(t)),lerp(6,8,e(t)),lerp(26,23,e(t)));cam.lookAt(0,4.2,0);}
 if(n==3){tag='ROUTE BY TIER';
  B(20,.3,2.4,M(0x2a2a2a),-4,.2,0);
  for(let i=0;i<10;i++){const u=((i/10)+t*.9)%1;const hard=i%4==0;const x=-14+u*20;const z=u>.62?(hard?-3.2:3.2)*e(cl((u-.62)*5)):0;A(chip(hard?'HARD':'easy',1.6,.7,1,hard?'#E8261A':'#141414','#fff',80),x+(u>.62?(u-.62)*14:0),.8,z)}
  B(.3,2,4,steel,6.2,1,0).rotation.y=.5;
  B(4,7,4,red,11,3.5,-4);lab('FRONTIER',11,8.2,-4,4.6,'#E8261A','#fff',70,.9);B(2.6,2.6,2.6,ink,11,1.3,4);lab('CHEAP',11,3.6,4,3,'#141414','#fff',80,.8);
  B(1.4,8,1.4,red,16,4,-4);lab('$40',16,9,-4,2,'#E8261A','#fff',90,.8);B(1.4,2,1.4,ink,16,1,4);lab('$10',16,3,4,2,'#141414','#fff',90,.8);lab('95% QUALITY',16,4.8,4,4,'#555','#fff',62,.8);
  lab('PLAN + CHECK',-5,5.6,-5,5.4,'#141414','#fff',60,.9);
  cam.position.set(lerp(-12,1,e(t)),lerp(8,11,e(t)),lerp(24,22,e(t)));cam.lookAt(5,3,0);}
 if(n==4){tag='MODELS RETIRE';
  B(30,.3,3,M(0x2a2a2a),-4,.2,0);
  [['GPT-5',0],['o3',1],['SONNET 4.5',2],['OPUS 4.5',3]].forEach(([nm,i])=>{const u=cl(t*1.3-i*.12);const x=-14+i*4.4+u*6;const fall=cl((x-8)/2.5);const c=B(3.6,2.2,2.4,i==3?M(0x555555):ink,Math.min(x,14)+fall*1.5,1.3-fall*fall*10,0);c.rotation.z=-fall*1.2;if(fall<1)lab(nm,Math.min(x,14)+fall*1.5,1.3,1.3,3.4,'#141414','#fff',56,.8).rotation.z=-fall*1.2;});
  lab('DEC 11',9,3.5,1.5,2.6,'#E8261A','#fff',80,.8);lab('JAN 22',1,3.5,1.5,2.6,'#555','#fff',80,.8);
  B(10,.3,4,wh,-5,.15,-7);B(4,2,2.4,t>.55?red:ink,-5,1.2,-7);const sw=e(cl((t-.55)*3));lab(t>.55?'NEW MODEL':'OLD MODEL',-5,1.2,-5.7,3.6,t>.55?'#E8261A':'#141414','#fff',60,.8);
  const cf=lab('MODEL = \u201cname\u201d',-5,5.2,-7,6.4,'#f7f5ef','#141414',58,1);tube([[-5,4.6,-7],[-5,3.1,-7]],red,.12);lab('CONFIG',-5,6.6,-7,3,'#E8261A','#fff',80,.7);
  lab('EVALS',3,1.2,-7,2.6,'#141414','#fff',90,.8);
  cam.position.set(lerp(-12,6,e(t)),lerp(5,9,e(t)),lerp(22,20,e(t)));cam.lookAt(-1,2.2,-2);}
 if(n==5){tag='MCP: ONE PLUG';
  const hub=A(new T.Mesh(new T.CylinderGeometry(2.4,2.4,1.4,6),red),0,3,0);hub.rotation.y=t*1.5;lab('MCP',0,5.4,0,3,'#E8261A','#fff',110,1.2);
  ['AGENT A','AGENT B','AGENT C','AGENT D'].forEach((w,i)=>{const y=.8+i*2.1,x=-11,z=0;lab(w,x,y,z,3.6,'#141414','#fff',70,.9);tube([[x+1.8,y,z],[-5,y,z],[-2,3,0]],steel,.07);const u=(t*1.3+i*.25)%1;A(new T.Mesh(new T.SphereGeometry(.22,12,10),red),lerp(x+1.8,-2,u),lerp(y,3,u),0)});
  ['CALENDAR','DRIVE','DATABASE','SEARCH'].forEach((w,i)=>{const y=.8+i*2.1,x=11;lab(w,x,y,0,3.8,i==1?'#E8261A':'#555','#fff',66,.9);tube([[2,3,0],[5,y,0],[x-1.9,y,0]],steel,.07);const u=(t*1.3+i*.25+.5)%1;A(new T.Mesh(new T.SphereGeometry(.22,12,10),ink),lerp(2,x-1.9,u),lerp(3,y,u),0)});
  lab('ANY AGENT',-11,9.2,0,4.4,'#141414','#fff',70,.9);lab('ANY TOOL SERVER',11,9.2,0,6,'#555','#fff',60,.9);
  lab('STATELESS',-3,-.0+.5,4,3.6,'#f7f5ef','#141414',70,.8);lab('server/discover',3.4,.5,4,5,'#f7f5ef','#141414',60,.8);
  cam.position.set(lerp(-5,5,e(t)),lerp(5,8,e(t)),lerp(24,22,e(t)));cam.lookAt(0,3.8,0);}
 if(n==6){tag='AGENTS ARE WATCHED';
  const sb=B(9,5.5,7,G,-8,2.9,0);sb.castShadow=false;
  const ag=lab('AGENT',-8+Math.sin(t*9)*.8+cl(t-.3)*0,2,0,2.8,'#E8261A','#fff',80,1);ag.rotation.y=Math.sin(t*7)*.3;
  A(chip('SANDBOX',3.6,.8,.3,'#141414','#fff',70),-8,6.7,3.4);
  const rule=cl((t-.45)*3);if(rule>0)B(.3,5.5*e(rule),7,red,-3.4,2.8*e(rule),0);
  const h=lerp(6.4,.3,e(cl((t-.5)*2.6)));B(2,h,2,red,4,h/2,0);B(2,1.4,2,M(0x555555),8,.7,0);lab('21-32%',4,h+1,0,3.2,'#E8261A','#fff',80,.9);lab('RULES UP FRONT',-3.4,7.2,0,5.8,'#E8261A','#fff',56,.8);lab('-96%',4,-.0+9.2,0,2.4,'#141414','#fff',90,.9);
  B(3.2,3,3.2,steel,12,1.5,-1);for(let i=0;i<6;i++){B(.15,3,.15,ink,10.6+i*.6,1.5,.8)}lab('LOG',12,3.9,-1,2.4,'#141414','#fff',90,.8);lab('OWNER',-8,-.0+.5,5,2.6,'#555','#fff',80,.8);lab('HARD LIMIT',15,1.2,3,4,'#E8261A','#fff',66,.8);
  cam.position.set(lerp(-10,6,e(t)),lerp(6,9,e(t)),lerp(22,22,e(t)));cam.lookAt(2,3,0);}
 }
 const S=(r,m,x=0,y=0,z=0)=>A(new T.Mesh(new T.SphereGeometry(r,24,16),m),x,y,z);
 const core=(x,y,z,r,sp=1)=>{const c=A(new T.Mesh(new T.IcosahedronGeometry(r,1),red),x,y,z);const w=A(new T.Mesh(new T.IcosahedronGeometry(r*1.22,1),new T.MeshBasicMaterial({color:0x141414,wireframe:true})),x,y,z);c.rotation.y=w.rotation.y=t*3*sp;c.rotation.x=w.rotation.x=t*1.5*sp;return c;};
 const gm=M(0x555555);
 if(ch==13){
 if(n==1){tag='BEYOND THE TEXT BOX';
  const u=cl(t*2.2),v=cl(t*2.2-.5);
  lab('TEXT IN',-10,5.2,0,3.4,'#555','#fff',80,.9);B(3,2.4,2.4,gm,-10,1.2,0);lab('TEXT',-10,1.2,1.3,2.4,'#555','#fff',90,.9);
  B(5,3,4,ink,0,1.5,0);lab('MODEL',0,1.5,2.1,3.6,'#141414','#fff',90,1);
  lab('TEXT OUT',10,5.2,0,3.6,'#555','#fff',80,.9);B(3,2.4,2.4,gm,10,1.2,0);
  tube([[-8,1.6,0],[-2.6,1.6,0]],red,.08);tube([[2.6,1.6,0],[8,1.6,0]],red,.08);
  if(u>.3){core(0,5.8*e(u),-2,1.5*e(u));lab('THINKS FIRST',0,8.6,-2,4.6,'#E8261A','#fff',70,.9)}
  if(v>.2){const k=e(v);[['IMAGE',-13,steel,'#E8261A'],['AUDIO',-10,wh,'#555'],['PDF',-7,wh,'#555']].forEach(([nm,x,m,c])=>{B(2.2*k,.4,2.2*k,m,x,7,-2);lab(nm,x,8.4,-2,2.4,c,'#fff',80,.8)})}
  cam.position.set(lerp(-6,6,e(t)),6,22);cam.lookAt(0,4,0);}
 if(n==2){tag='THINKING TOKENS';
  B(9,6,6,G,-2,3,0);const N=Math.floor(38*e(cl(t*1.4)));for(let i=0;i<N;i++){S(.38,red,-5.4+(i%9)*1.05,.45+Math.floor(i/9)*.9,-1.5+rr(i)*3)}
  lab('HIDDEN SCRATCHPAD',-2,6.9,0,6.4,'#555','#fff',60,.9);
  B(3,2,2,wh,7,1,0);lab('ANSWER',7,1,1.1,2.6,'#141414','#fff',80,.8);tube([[3,1.4,0],[5.4,1.4,0]],red,.08);
  B(4,3,1,ink,7,7,0);lab('BILLED',7,8.5,.6,3.4,'#E8261A','#fff',80,.8);lab(String(Math.floor(38*e(cl(t*1.4))*140))+' TOKENS',7,6.6,.6,3.8,'#141414','#fff',60,.8);
  lab('SLOWER FIRST WORD',-2,-.0-.3,5,5,'#555','#fff',60,.8);
  cam.position.set(lerp(-8,4,e(t)),7,22);cam.lookAt(1,3,0);}
 if(n==3){tag='THE EFFORT DIAL';
  const d=A(new T.Mesh(new T.CylinderGeometry(2.6,2.6,1,40),ink),-8,2.5,0);d.rotation.x=Math.PI/2;
  const a=lerp(-1.1,1.1,e(cl(t*1.2)));const nd=B(.35,2.2,.35,red,-8+Math.sin(a)*1.1,2.5+Math.cos(a)*1.1,.7);nd.rotation.z=-a;
  lab('LOW',-11,-.0+.6,1,2,'#555','#fff',80,.8);lab('MED',-8,.6,1,2,'#555','#fff',80,.8);lab('HIGH',-5,.6,1,2,'#E8261A','#fff',80,.8);lab('EFFORT',-8,6,0,3.6,'#141414','#fff',90,.9);
  const k=e(cl(t*1.2));B(2.4,.4+k*7,2.4,red,2,(.4+k*7)/2,0);lab('COST',2,.4+k*7+.8,0,2.6,'#E8261A','#fff',80,.8);
  B(2.4,.4+k*5,2.4,ink,7,(.4+k*5)/2,0);lab('WAIT',7,.4+k*5+.8,0,2.6,'#141414','#fff',80,.8);
  B(2.4,.4+k*2.5,2.4,gm,12,(.4+k*2.5)/2,0);lab('QUALITY',12,.4+k*2.5+.8,0,3.6,'#555','#fff',70,.8);
  cam.position.set(lerp(-4,2,e(t)),7,23);cam.lookAt(1,3,0);}
 if(n==4){tag='GOALS, THEN ROUTE';
  lab('GOAL + LIMITS',-12,5.5,0,5,'#141414','#fff',70,1);const x1=lab('THINK STEP BY STEP',-12,3.4,0,6.2,'#b8bcc2','#555',54,.9);B(6.4,.12,.3,red,-12,3.4,.3).rotation.z=.06;
  B(3,3,3,steel,-5,1.5,0);lab('ROUTER',-5,1.5,1.6,2.6,'#141414','#fff',80,.8);
  const u=cl(t*1.6);tube([[-3.4,1.6,0],[0,1.6,2.5],[5,4.6,2.5]],red,.07);tube([[-3.4,1.6,0],[0,1.2,-2.5],[5,1.2,-2.5]],ink,.07);
  core(7,5,2.5,1.6);lab('PLAN + CHECK',7,8.2,2.5,5,'#E8261A','#fff',70,.9);
  B(3,2,3,ink,7,1,-2.5);lab('CHEAP: EXTRACT',7,1,-.9,4.4,'#141414','#fff',60,.8);
  for(let i=0;i<4;i++){const q=cl(u*2-i*.3);B(.8,.8,.8,i%2?ink:red,-5+q*9-1,.4,-.0+(i%2?-2.5:2.5)*q)}
  cam.position.set(lerp(-6,4,e(t)),7,23);cam.lookAt(-1,3,0);}
 if(n==5){tag='EVERYTHING BECOMES TOKENS';
  [['IMAGE',-9,2.6],['PDF PAGE',-9,6.4],['AUDIO',-9,10]].forEach(([s,x,y],i)=>{B(3,2.4,.6,i==0?steel:wh,x,y/1.3,0);lab(s,x,y/1.3,.5,2.8,'#141414','#fff',60,.8);});
  B(1.2,10,5,steel,-3.6,4,0);lab('TOKENIZER',-3.6,9.6,0,4.4,'#141414','#fff',70,.9);
  const N=[26,10,14];[0,1,2].forEach(r=>{for(let i=0;i<Math.floor(N[r]*e(cl(t*1.5)));i++){B(.5,.5,.5,r==0?red:ink,-1.5+(i%13)*.62,.4+r*2.6+Math.floor(i/13)*.6,2)}});
  lab('BIG PHOTO = MANY TOKENS',2,6.6,2,7,'#E8261A','#fff',56,.9);
  const sh=lerp(3,1.2,e(cl((t-.5)*2)));B(sh,sh*.8,.6,steel,11,2,-3);lab('DOWNSCALE',11,5,-3,4,'#555','#fff',70,.8);
  cam.position.set(lerp(-8,2,e(t)),7,22);cam.lookAt(0,4,0);}
 if(n==6){tag='EXTRACT, VALIDATE, RETRY';
  B(3,2.4,.6,wh,-11,1.5,0);lab('DOC',-11,1.5,.4,2,'#141414','#fff',80,.8);core(-6,1.8,0,1.1);lab('READ',-6,4,0,2,'#555','#fff',80,.8);
  lab('JSON',-1.6,1.8,0,2.2,'#141414','#fff',90,.8);
  B(.5,5,5,steel,2,2.5,0);B(.5,5,.3,red,2,2.5,2.4);lab('VALIDATOR',2,6.2,0,4,'#141414','#fff',70,.9);lab('TOTALS ADD UP?',2,-.0-.3,3,5.2,'#555','#fff',56,.8);
  B(3,1.4,2.4,ink,8,.7,3);lab('TRUSTED',8,.7,4.3,2.8,'#141414','#fff',70,.7);B(3,1.4,2.4,gm,11,.7,-4);lab('HUMAN',11,.7,-2.8,2.4,'#555','#fff',80,.7);
  tube([[3,1.5,0],[6,1.5,3]],red,.07);tube([[3,1.5,0],[9.4,1.2,-4]],ink,.07);
  const inj=lab('IGNORE RULES',-1,4.2,0,3.4,'#E8261A','#fff',60,.8);inj.position.x=lerp(-4,1.2,e(cl(t*1.6)));lab('IMAGE TEXT = UNTRUSTED',-4,9,0,6,'#E8261A','#fff',56,.8);
  tube([[0,2.2,0],[-3,4,0],[-6,2.6,0]],red,.04);
  cam.position.set(lerp(-6,3,e(t)),7,23);cam.lookAt(-1,3,0);}
 }
 if(ch==14){
 if(n==1){tag='THE GOAL';
  B(7,.5,6,wh,-8,.25,0);for(let i=0;i<5;i++){B(2.6,.18,1.8,i%2?steel:wh,-8+(i%2)*.4,.7+i*.22,0).rotation.y=(i-2)*.12}lab('YOUR NOTES',-8,2.6,0,4.2,'#141414','#fff',70,.9);
  lab('QUESTION',-2,3.5,0,3.6,'#555','#fff',80,.9);core(2.6,3.2,0,1.4);
  B(4.4,2.2,.8,wh,9,3.2,0);lab('ANSWER',9,3.9,.5,3.4,'#141414','#fff',80,.8);lab('SOURCE: p.4',9,2.6,.5,3.6,'#E8261A','#fff',64,.8);
  tube([[-.6,3.5,0],[1,3.4,0]],red,.07);tube([[4.2,3.2,0],[6.6,3.2,0]],red,.07);tube([[-6,2.2,0],[2.6,5.4,-2],[8,5,0]],ink,.04);
  lab('NEVER ACTS ON ITS OWN',2,8.6,0,7.6,'#E8261A','#fff',60,.9);
  cam.position.set(lerp(-6,5,e(t)),7,22);cam.lookAt(1,3.4,0);}
 if(n==2){tag='GOLDEN QUESTIONS FIRST';
  const q=['Q1','Q2','Q3','Q4','Q5','Q6'];q.forEach((s,i)=>{const u=cl(t*2.2-i*.18);const no=i>=4;const c=B(2.6,3.4,.3,no?red:wh,-9+i*3.6,1.7+(1-e(u))*6,0);lab(s,-9+i*3.6,2.8+(1-e(u))*6,.25,1.6,no?'#E8261A':'#141414','#fff',90,.8);lab(no?'NO ANSWER':'EXPECTED',-9+i*3.6,1.3+(1-e(u))*6,.25,2.4,no?'#141414':'#555','#fff',56,.6)});
  lab('GOLDEN DATASET',2,8.6,0,6,'#141414','#fff',70,1);lab('"I COULD NOT FIND THAT"',8,5.8,2,8,'#E8261A','#fff',56,.9);
  cam.position.set(lerp(-5,5,e(t)),7,22);cam.lookAt(1,3.2,0);}
 if(n==3){tag='THE SIMPLEST PIPELINE';
  const st=['CHUNK','EMBED','STORE','RETRIEVE','PROMPT','ANSWER'];st.forEach((s,i)=>{B(2.8,1.6,2.4,i==5?red:ink,-12.5+i*5,.8,0);lab(s,-12.5+i*5,.8,1.3,2.6,i==5?'#E8261A':'#141414','#fff',56,.7);if(i<5)tube([[-11+i*5,1,0],[-9.2+i*5,1,0]],red,.06)});
  for(let i=0;i<14;i++){S(.22,red,-2.5+rr(i)*3,3+rr(i+2)*3,-1+rr(i+5)*2)}
  const u=cl(t*1.5);const gauge=A(new T.Mesh(new T.TorusGeometry(2,.2,12,40,Math.PI),steel),12,5,0);const nd=B(.2,2,.2,red,12,5,.2);const a=lerp(-1.3,.3,e(u));nd.rotation.z=-a;nd.position.set(12+Math.sin(a)*1,5+Math.cos(a),.3);lab('BASELINE SCORE',12,8,0,5.2,'#E8261A','#fff',60,.9);
  lab('CITES SOURCES',7.5,3.6,2,4.2,'#555','#fff',60,.8);
  cam.position.set(lerp(-8,6,e(t)),8,24);cam.lookAt(0,3,0);}
 if(n==4){tag='ONE CHANGE AT A TIME';
  B(1.2,7,1.2,steel,-6,3.5,0);const a=lerp(.9,-.9,e(cl(t*1.4)));const lv=B(.4,5,.4,red,-6+Math.sin(a)*2.2,7+Math.cos(a)*2.2-2.2,0);lv.rotation.z=-a;lab('ONE LEVER',-6,9.4,0,4,'#141414','#fff',80,.9);
  const sc2=[2,3.2,4.6,3.8,5.8];sc2.forEach((h,i)=>{const u=cl(t*2.4-i*.25);const hh=Math.max(.2,h*e(u));B(1.6,hh,1.6,i==3?gm:ink,1+i*2.4,hh/2,0);lab(i==3?'DROP':'KEEP',1+i*2.4,hh+.8,0,1.9,i==3?'#555':'#E8261A','#fff',70,.7)});
  lab('EVAL SCORE',6,9.4,0,5,'#141414','#fff',80,.9);lab('CHUNK SIZE / PROMPT / KEYWORDS',4,-.0-.4,4,10,'#555','#fff',50,.8);
  cam.position.set(lerp(-5,4,e(t)),7,22);cam.lookAt(2,3.4,0);}
 if(n==5){tag='SAFE AND PRODUCTION-SHAPED';
  B(1,6,6,steel,-8,3,0);B(1,6,.3,red,-8,3,3);lab('DATA, NOT ORDERS',-8,7.3,0,5.6,'#E8261A','#fff',64,.9);
  for(let i=0;i<4;i++){B(2,1.2,1.4,wh,-13+((t*3+i*.25)%1)*4,.7,i*1.4-2)}
  core(-2,3,0,1.5);B(4.4,2.4,.5,wh,3,6,-2);lab('MODEL = "name"',3,6,-1.7,4,'#141414','#fff',60,.9);lab('CONFIG',3,8,-2,2.6,'#E8261A','#fff',80,.7);
  const r2=A(new T.Mesh(new T.TorusGeometry(1.6,.18,12,36),ink),9,2.4,0);r2.rotation.y=t*3;lab('RETRY',9,5,0,2.4,'#555','#fff',80,.8);
  B(2.4,2.4,.4,gm,13,2,-1);lab('LOG',13,2,-.7,1.8,'#555','#fff',90,.8);
  B(.6,1.4,.6,red,13,5.6,0);lab('SPEND LIMIT',13,7.2,0,4.4,'#E8261A','#fff',60,.8);
  cam.position.set(lerp(-6,5,e(t)),7,25);cam.lookAt(1,3,0);}
 if(n==6){tag='SHIP, THEN KEEP CHECKING';
  const names=['REAL QUESTIONS','GOLDEN SET','EVAL','DEPLOY'];names.forEach((s,i)=>{const a=i/4*Math.PI*2+t*.9;const x=Math.cos(a)*7,z=Math.sin(a)*4.2;B(4.4,1.6,2,i==2?red:ink,x,1.6,z);lab(s,x,1.6,z+1.1,4.2,i==2?'#E8261A':'#141414','#fff',52,.7)});
  const tr=A(new T.Mesh(new T.TorusGeometry(7,.08,10,80),steel),0,.9,0);tr.rotation.x=Math.PI/2;tr.scale.y=.6;
  ['GOLDEN QUESTIONS','CITES SOURCES','REFUSES UNKNOWNS','EVAL AFTER EACH CHANGE'].forEach((s,i)=>{const u=cl(t*2.2-i*.2);if(u>0){B(.7,.7,.2,red,-4.8,7.6-i*1.2,0);lab(s,.3,7.6-i*1.2,0,8,'#141414','#fff',50,.8)}});
  cam.position.set(lerp(-3,3,e(t)),9,22);cam.lookAt(0,3,0);}
 }
 return tag;
}
window.draw=(ch,s,tt,cap0)=>{
 sc.children.slice().forEach(o=>{if(!base.includes(o)){sc.remove(o);o.traverse(x=>{if(x.geometry)x.geometry.dispose();if(x.material){[].concat(x.material).forEach(m=>{if(m!==G&&m!==GR)m.dispose()})}})}});
 const tag=scene(ch,s,tt);
 const dv=new T.Vector3();cam.getWorldDirection(dv);cam.position.addScaledVector(dv,-(s==1&&ch==7?0:ch==8?7:8));
 r.render(sc,cam);
 document.getElementById('ov').innerHTML=`<div style="position:absolute;left:36px;top:26px;font-size:14px;letter-spacing:2px;font-weight:700;color:#111">GENAI BASICS / CH ${ch} / <span style="color:#E8261A">${tag}</span></div><div style="position:absolute;right:36px;top:26px;font-size:14px;letter-spacing:2px;font-weight:700;color:#E8261A">0${s} / 06</div><div style="position:absolute;left:36px;right:36px;bottom:26px;font-size:30px;font-weight:800;letter-spacing:-.5px;color:#111;line-height:1.15"><span style="background:#F4F2EC;padding:${cap0?'2px 8px':'0'};box-decoration-break:clone;-webkit-box-decoration-break:clone">${cap0||''}</span></div>`;
};
window.ready=true;
</script></body></html>
