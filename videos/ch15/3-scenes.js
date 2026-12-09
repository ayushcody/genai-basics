 if(ch==15){
 if(n==1){tag='NOISE TO PICTURE';
  const u=e(cl(t*1.6));
  for(let i=0;i<40;i++){const sc2=.14+rr(i)*.12;const x0=-11+(rr(i)-.5)*7,y0=3.5+(rr(i+9)-.5)*6,z0=(rr(i+4)-.5)*6;
   const x1=-2.2+(i%8)*.62,y1=2+Math.floor(i/8)*.62,z1=0;
   A(new T.Mesh(new T.BoxGeometry(sc2*2,sc2*2,sc2*2),i%7==0?red:ink),lerp(x0,x1,u),lerp(y0,y1,u),lerp(z0,z1,u));}
  B(6,4.2,.3,wh,.3,3.1,-.4);lab('PICTURE',.3,5.9,.1,3.4,'#141414','#fff',80,.8);
  lab('NOISE',-11,7.6,0,3,'#555','#fff',80,.8);
  for(let i=0;i<5;i++){const uu=cl(t*2-i*.15);B(1,uu*1.5+.2,.8,i==4?red:steel,-8+i*1.4,(uu*1.5+.2)/2,3.4)}
  lab('STEPS',-5.2,2.6,3.4,2.6,'#141414','#fff',80,.8);lab('GUIDED BY THE PROMPT',3,8,0,7,'#E8261A','#fff',56,.8);
  cam.position.set(lerp(-8,2,e(t)),7,24);cam.lookAt(-1,3.6,0);}
 if(n==2){tag='LATENT SPACE';
  B(6,6,.5,wh,-11,3.5,0);lab('IMAGE',-11,7.4,.3,3.4,'#141414','#fff',80,.9);
  tube([[-7.6,3.5,0],[-4.4,3.5,0]],red,.08);
  for(let i=0;i<16;i++){const u=cl(t*2.4-i*.06);B(.7*e(u)+.05,.7*e(u)+.05,.5,i%5==0?red:steel,-2.6+(i%4)*1,.8+Math.floor(i/4)*1,0)}
  lab('LATENT GRID',-1.2,6,0,4.6,'#E8261A','#fff',70,.9);
  tube([[.9,3.5,0],[4.2,3.5,0]],red,.08);
  B(6,6,.5,wh,8,3.5,0);lab('IMAGE',8,7.4,.3,3.4,'#141414','#fff',80,.9);
  lab('ENCODE',-6,5.2,0,2.8,'#555','#fff',70,.7);lab('DECODE',2.6,5.2,0,2.8,'#555','#fff',70,.7);
  lab('FINE DETAIL CAN WARP',8,1.2,3.4,6,'#E8261A','#fff',56,.7);
  cam.position.set(lerp(-6,4,e(t)),8,26);cam.lookAt(-1,3.4,0);}
 if(n==3){tag='PROMPT AS SHOT LIST';
  const parts=['SUBJECT','SETTING','STYLE','LIGHT','CAMERA'];
  parts.forEach((s,i)=>{const u=cl(t*2.4-i*.15);const c=A(chip(s,3.4,.9,.7,i==2?'#E8261A':'#141414','#fff',64),lerp(-24,-13,e(u)),.8+i*1.6,0);c.rotation.y=(1-e(u))*2;});
  B(7,5,.5,wh,6,3,0);lab('FRAME',6,6.2,.3,3,'#141414','#fff',80,.8);
  parts.forEach((s,i)=>{tube([[-11.2,.8+i*1.6,0],[2.2,2.4+Math.sin(i*2)*1.2,0]],i==2?red:steel,.05)});
  lab('NO TEXT, NO WATERMARK',-2,.5,4,7.4,'#555','#fff',50,.7);
  lab('NEGATIVES',-13,9,0,4,'#555','#fff',70,.8);
  cam.position.set(lerp(-6,4,e(t)),8,24);cam.lookAt(-2,3.6,0);}
 if(n==4){tag='ONE KNOB AT A TIME';
  for(let i=0;i<3;i++){B(4.4,3.2,.4,wh,-8+i*7,3.2,0);lab(['SOFT LIGHT','RIM LIGHT','OVERHEAD'][i],-8+i*7,5.4,.3,3.4,i==1?'#E8261A':'#141414','#fff',52,.6);
   B(1.6,1.2,.6,i==1?red:ink,-8+i*7,2.6,.4)}
  const dl=A(new T.Mesh(new T.TorusGeometry(1.8,.3,20,48),steel),8,9,-2);const a=lerp(-.8,.8,e(cl(t*1.5)));const nd=B(.2,1.8,.2,red,8+Math.sin(a)*1.1,9+Math.cos(a)*1.1,-1.6);nd.rotation.z=-a;
  lab('LIGHTING',8,11.8,-2,3.6,'#141414','#fff',70,.9);
  B(1.6,1.6,.6,red,-13,1.4,3);lab('SEED',-13,3.2,3,2.2,'#E8261A','#fff',80,.8);lab('FIXED',-13,.4,4.4,2.2,'#555','#fff',70,.7);
  cam.position.set(lerp(-6,4,e(t)),7,24);cam.lookAt(-1,4,0);}
 if(n==5){tag='STILLS BEFORE CLIPS';
  for(let i=0;i<4;i++){B(3.4,2.4,.4,wh,-12+i*4.6,1.6,0);lab('SHOT '+(i+1),-12+i*4.6,3.4,.3,2.8,'#141414','#fff',60,.7)}
  lab('STORYBOARD FIRST',-5,5.6,0,6.4,'#141414','#fff',64,.9);
  const u=(t*1.2)%1;for(let i=0;i<6;i++){B(2.2,1.6,.3,i==2?red:ink,-8+i*3+lerp(0,-3,u),7.6,-3)}
  B(30,.3,.3,steel,0,6.6,-3);B(30,.3,.3,steel,0,8.7,-3);lab('CLIP',11,10,-3,2.2,'#E8261A','#fff',90,.8);
  for(let i=0;i<6;i++){const uu=cl(t*1.8-i*.1);B(.9,uu*5+.2,.9,i>3?red:steel,7+i*1.1,(uu*5+.2)/2,2)}
  lab('COST CLIMBS',9.8,5.9,2,4.2,'#E8261A','#fff',60,.8);lab('FACES DRIFT',-12,5.4,2.5,4,'#555','#fff',60,.8);
  cam.position.set(lerp(-6,4,e(t)),8,26);cam.lookAt(0,4,0);}
 if(n==6){tag='CONSENT AND DISCLOSURE';
  B(8,5.5,.5,G,-7,2.9,0);lab('REAL PERSON',-7,6.4,0,5,'#141414','#fff',70,.9);
  const x1=B(.5,7,.5,red,-7,2.9,.6);x1.rotation.z=Math.PI/4;const x2=B(.5,7,.5,red,-7,2.9,.6);x2.rotation.z=-Math.PI/4;
  lab('NO CONSENT, NO FAKE',-7,7.6,0,7.2,'#E8261A','#fff',64,.9);
  B(6,3.4,.5,wh,7,2.4,0);lab('MADE WITH AI',7,3,.3,5,'#141414','#fff',66,.9);lab('DISCLOSE',7,5.4,0,3.6,'#E8261A','#fff',70,.9);
  B(2.4,2.4,.4,steel,13,1.8,-2);lab('C2PA',13,1.8,-1.7,2.4,'#555','#fff',80,.7);lab('PROVENANCE',13,3.8,-2,4.4,'#555','#fff',60,.7);
  cam.position.set(lerp(-4,4,e(t)),7,24);cam.lookAt(0,3.6,0);}
 }
 if(ch==16){
 if(n==1){tag='THREE SHAPES';
  const cols=[['AUTOCOMPLETE','NEXT FEW LINES',-11],['CHAT','ASKS AND ANSWERS',0],['AGENT','EDITS + RUNS TESTS',11]];
  cols.forEach(([nm,sub,x],i)=>{
   B(8,.4,5,ink,x,.2,0);lab(nm,x,8.8,0,5.6,i==2?'#E8261A':'#141414','#fff',66,.9);lab(sub,x,.9,2.6,4.4,'#555','#fff',52,.6);});
  A(chip('code',2,.7,.6,'#141414','#fff',80),-12.6,2,0);A(chip('+ lines',2.2,.7,.6,'#E8261A','#fff',64),-10,2,0);
  B(3,1.4,1.4,wh,-1.4,2.4,0);B(3,1.4,1.4,gm,1.4,4.4,0);
  const tr=A(new T.Mesh(new T.TorusGeometry(2.4,.18,14,60),red),11,3.6,0);tr.rotation.x=Math.PI/2;
  const a2=t*Math.PI*3;A(new T.Mesh(new T.SphereGeometry(.5,20,14),ink),11+Math.cos(a2)*2.4,3.9,Math.sin(a2)*2.4);
  ['READ','EDIT','TEST'].forEach((w,i)=>{const aa=i/3*Math.PI*2+.5;lab(w,11+Math.cos(aa)*2.4,1.2,Math.sin(aa)*2.4,2,'#141414','#fff',64,.6)});
  lab('CONTROL',-11,6.8,0,3.4,'#555','#fff',64,.8);lab('SPEED',11,6.8,0,2.8,'#555','#fff',64,.8);
  cam.position.set(lerp(-8,6,e(t)),8,26);cam.lookAt(0,4,0);}
 if(n==2){tag='CONTEXT IS THE GAME';
  core(2,3.4,0,1.5);
  [['RIGHT FILES',-11,6.5,'#141414'],['FULL ERROR',-11,3.5,'#E8261A'],['AGENTS.MD',-11,.5,'#141414']].forEach(([s,x,y,c],i)=>{const u=cl(t*2-i*.2);lab(s,lerp(-24,x,e(u)),y,0,4.4,c,'#fff',64,.8);tube([[x+2.6,y,0],[0,3.4,0]],steel,.05)});
  lab('SMALL TASKS',8,6.5,0,4.6,'#141414','#fff',70,.9);
  for(let i=0;i<5;i++){B(1.4,1.4,1.4,i<1?red:ink,4+i*2,.8,0);if(i<4)tube([[4.8+i*2,.8,0],[5.4+i*2,.8,0]],steel,.05)}
  lab('90% PER STEP',6.6,4.6,2.5,4.4,'#E8261A','#fff',56,.7);lab('60% OVER FIVE',11.5,3.4,0,5,'#555','#fff',56,.7);
  cam.position.set(lerp(-6,5,e(t)),7,24);cam.lookAt(-1,3.4,0);}
 if(n==3){tag='PLAUSIBLY WRONG';
  B(9,6,.6,wh,-5,3.2,0);lab('IT COMPILES',-5,5.8,.4,4.4,'#141414','#fff',64,.8);
  for(let i=0;i<5;i++)B(6.5,.5,.2,i==2?red:gm,-5,4.6-i*.8,.4);
  const mg=A(new T.Mesh(new T.TorusGeometry(1.6,.24,16,48),ink),-5+Math.sin(t*2)*2,3,2);B(.3,2.4,.3,ink,-5+Math.sin(t*2)*2+1.9,1.6,2).rotation.z=-.7;
  B(.24,4,.24,red,7,2.6,0).rotation.z=.5;B(3,1,1,red,8.6,1.2,0);lab('INVENTED API',8.4,4.2,0,5,'#E8261A','#fff',60,.8);
  lab('DROPPED EDGE CASE',8.2,6.6,0,6.4,'#555','#fff',56,.8);
  B(2.6,1.6,.5,steel,12.4,.9,2);lab('SECRET',12.4,1,2.35,2.4,'#555','#fff',64,.6);
  cam.position.set(lerp(-6,4,e(t)),6,24);cam.lookAt(0,3.4,0);}
 if(n==4){tag='REVIEW EVERY LINE';
  B(7,5,.5,wh,-8,3,0);lab('PULL REQUEST',-8,6,.3,5,'#141414','#fff',64,.9);
  ['READ EVERY LINE','RUN IT','DISTRUST POLISHED'].forEach((s,i)=>{const u=cl(t*2.2-i*.2);if(u>0){B(.7,.7,.2,red,-10.6,4.4-i*1.2,.3);lab(s,-6.6,4.4-i*1.2,.3,5.4,'#141414','#fff',52,.7)}});
  B(8,6,.5,gm,6,3.4,0);lab('DIFF',6,6.9,.3,2.6,'#f7f5ef','#141414',70,.8);
  ['- deleted test','+ api_key = "sk-"','+ print(debug)','+ 500 lines'].forEach((s,i)=>{const c=i<2?'#E8261A':'#141414';lab(s,6,5.2-i*1.1,.35,6,c,'#fff',52,.6)});
  B(2.2,2.8,.4,red,12.6,2,-1);lab('FLAG',12.6,4,-1,2.2,'#E8261A','#fff',70,.7);
  cam.position.set(lerp(-6,5,e(t)),7,24);cam.lookAt(0,3.6,0);}
 if(n==5){tag='TESTS ARE THE NET';
  core(-9,7,0,1.1);lab('AGENT',-9,9.4,0,3,'#E8261A','#fff',70,.9);
  const u=cl(t*1.6);const cy=lerp(7,2.4,e(u));B(2.4,1.6,1.6,ink,-9,cy,0);lab('CHANGE',-9,cy,1,3,'#141414','#fff',60,.7);
  for(let i=0;i<7;i++){B(.14,.2,6,steel,-12+i*1,.9,0)}
  B(6.4,.3,.3,red,-9,1,3.1);B(6.4,.3,.3,red,-9,1,-3.1);lab('TEST SUITE',-9,.3,4.4,4.2,'#141414','#fff',64,.8);
  B(9,.6,.6,steel,6,6.4,0);const p=e(cl(t*1.8));B(9*p+.1,.7,.7,red,6-4.5*(1-p),6.4,.15);lab('RUN THE WHOLE SUITE',6,8,0,6.8,'#141414','#fff',60,.9);
  lab('ALWAYS-PASSING TEST PROVES NOTHING',3,2,.5,9.4,'#E8261A','#fff',44,.6);
  cam.position.set(lerp(-6,4,e(t)),7,24);cam.lookAt(-1,3.6,0);}
 if(n==6){tag='YOU OWN THE COMMIT';
  B(6,4.4,.5,wh,-7,3,0);lab('COMMIT',-7,5.8,.3,3.6,'#141414','#fff',70,.9);
  tube([[-9,1.8,.4],[-8,2.6,.4],[-7,1.6,.4],[-6,2.4,.4],[-5,1.9,.4]],red,.09);
  lab('YOUR NAME ON IT',-7,.9,3.2,5.4,'#E8261A','#fff',60,.8);
  core(4,3,0,1.4);lab('TAKES THE TYPING',4,6,0,6,'#555','#fff',56,.8);
  B(4,2.6,.5,wh,11,2,0);lab('THINKING',11,2.4,.3,3.6,'#141414','#fff',64,.8);lab('STAYS WITH YOU',11,5,0,5.4,'#E8261A','#fff',60,.8);
  cam.position.set(lerp(-4,5,e(t)),6,22);cam.lookAt(1,3.2,0);}
 }
