const core=(x,y,z,s=1.2,rot=0)=>{const c=A(new T.Mesh(new T.IcosahedronGeometry(s,2),M(0xE8261A,{roughness:.15,metalness:.6})),x,y,z);c.rotation.y=rot;const w=A(new T.Mesh(new T.IcosahedronGeometry(s*1.3,1),new T.MeshBasicMaterial({color:0x141414,wireframe:true})),x,y,z);w.rotation.y=-rot;return c;};
if(n==1){tag='CHATBOT VS AGENT';
 A(new T.Mesh(new T.CylinderGeometry(2,2.3,1,32),ink),-8,.5,0);core(-8,2.8,0,1.4,t*4);A(chip('CHATBOT',3,.7,.2,'#141414','#fff',80),-8,5.2,0);
 A(chip('answer',2.2,.9,.5,'#f7f5ef','#141414',80),-4.8+Math.sin(t*5)*.2,2.8,0);
 A(new T.Mesh(new T.CylinderGeometry(1.6,2,1,32),ink),4,.5,0);
 const a1=Math.sin(t*6)*.9;
 const g=new T.Group();g.position.set(4,1,0);g.rotation.y=Math.sin(t*3)*1.2;sc.add(g);
 const s1=new T.Mesh(new T.BoxGeometry(.7,3.4,.7),red);s1.position.y=1.7;s1.castShadow=true;g.add(s1);
 const j=new T.Group();j.position.y=3.4;j.rotation.z=a1;g.add(j);const s2=new T.Mesh(new T.BoxGeometry(.6,3,.6),steel);s2.position.y=1.5;s2.castShadow=true;j.add(s2);
 const cl=new T.Mesh(new T.BoxGeometry(1.1,.4,.9),ink);cl.position.y=3.1;j.add(cl);
 A(chip('AGENT',3,.7,.2,'#E8261A','#fff',80),4,7.6,0);
 [['SEARCH',-1.5],['BOOK',1.5],['CALENDAR',4.5]].forEach(([w,z])=>{const x=9;A(new T.Mesh(new T.BoxGeometry(2.4,1.2,2.4),M(0x333333)),x,.6,z*1.6-2);A(chip(w,2.2,.6,.2,'#f7f5ef','#141414',60),x,1.6,z*1.6-.6);});
 cam.position.set(lerp(-6,16,e(t)),lerp(5,8,e(t)),lerp(16,13,e(t)));cam.lookAt(2,2.5,0);
}
if(n==2){tag='THE AGENT LOOP';
 const tr=A(new T.Mesh(new T.TorusGeometry(6,.2,16,100),steel),0,1,0);tr.rotation.x=Math.PI/2;
 [['THINK',0],['ACT',1],['OBSERVE',2]].forEach(([w,i])=>{const a=i/3*Math.PI*2+Math.PI/2;const x=Math.cos(a)*6,z=Math.sin(a)*6;
  A(new T.Mesh(new T.CylinderGeometry(1.6,1.8,.8,32),ink),x,.4,z);
  if(i==0)core(x,2.4,z,1,t*8);if(i==1)A(new T.Mesh(new T.BoxGeometry(2,1.6,2),red),x,1.6,z);
  if(i==2){A(new T.Mesh(new T.TorusGeometry(.9,.25,12,32),ink),x,2,z);A(new T.Mesh(new T.CylinderGeometry(.7,.7,.1,32),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.4})),x,2,z).rotation.x=Math.PI/2;}
  A(chip(w,2.6,.7,.2,'#f7f5ef','#141414',70),x*1.0,3.9,z);});
 const a=t*Math.PI*2*3+Math.PI/2;const p=A(chip('GOAL',1.6,.8,.8,'#E8261A','#fff',80),Math.cos(a)*6,1.8,Math.sin(a)*6);p.rotation.y=-a;
 A(chip('CODE RUNS THE TOOLS',5,.8,.3,'#141414','#fff',36),0,.5,8);
 cam.position.set(lerp(-10,10,e(t)),lerp(14,11,e(t)),lerp(17,17,e(t)));cam.lookAt(2,1.5,0);
}
if(n==3){tag='FUNCTION CALLING';
 core(-9,3,0,1.5,t*5);
 A(new T.Mesh(new T.CylinderGeometry(2,2.4,1,32),ink),-9,.5,0);
 [['name','search_flights'],['date','2026-11-17'],['to','"BOM"']].forEach(([k,v],i)=>A(chip(k+': '+v,4.2,.7,.4,i?'#555555':'#141414','#fff',50),-9,5.4+i*.9,2.4));
 const u=(t*1.3)%1;
 A(chip('{call}',2,.8,.8,'#E8261A','#fff',80),lerp(-6,12,e(u)),2.2+Math.sin(u*3.14)*1.2,0);
 [-1,1].forEach(s=>A(new T.Mesh(new T.BoxGeometry(.5,5,.5),steel),0,2.5,s*2));A(new T.Mesh(new T.BoxGeometry(.5,.5,4.5),steel),0,5,0);A(chip('VALIDATE',2.6,.7,.2,'#141414','#fff',70),0,6,0);
 A(new T.Mesh(new T.BoxGeometry(4,3,4),ink),8,1.5,0);A(chip('YOUR CODE RUNS IT',3.8,.7,.2,'#E8261A','#fff',50),8,3.6,2.1);
 const v=Math.max(0,Math.min(1,(t-.6)*2.5));A(chip('result',2,.8,.8,'#f7f5ef','#141414',80),lerp(8,-5,e(v)),lerp(.8,.5,v),4);
 cam.position.set(lerp(-14,10,e(t)),lerp(6,8,e(t)),lerp(14,14,e(t)));cam.lookAt(0,2.5,0);
}
if(n==4){tag='WHY AGENTS FAIL';
 A(new T.Mesh(new T.BoxGeometry(3.4,.4,3.4),ink),-10,.2,0);const k=A(new T.Mesh(new T.TorusKnotGeometry(1.1,.3,100,12),red),-10,2,0);k.rotation.set(t*6,t*4,0);A(chip('NO STOP RULE',3.4,.7,.2,'#E8261A','#fff',50),-10,4.6,1.8);
 A(new T.Mesh(new T.BoxGeometry(3.4,.4,3.4),ink),-4,.2,0);A(new T.Mesh(new T.BoxGeometry(2,1.4,2),M(0x555555)),-4,1.1,0);A(chip('ERROR',1.8,.6,.2,'#E8261A','#fff',70),-4,2.5+Math.sin(t*10)*.1,0);A(chip('"OK"',1.6,.7,.3,'#f7f5ef','#141414',90),-4,3.4,1.2);A(chip('SWALLOWED',3,.7,.2,'#E8261A','#fff',50),-4,4.6,1.8);
 A(new T.Mesh(new T.BoxGeometry(3.4,.4,3.4),ink),2,.2,0);for(let i=0;i<10;i++){const d=Math.min(1,t*1.5)*i*.12;A(chip('s'+(i+1),1.8,.55,1.8,i>6?'#E8261A':'#141414','#fff',70),2+Math.sin(i*.9)*d*1.3,.7+i*.58,0);}A(chip('DRIFT',3,.7,.2,'#E8261A','#fff',50),2,6.9,1.8);
 A(new T.Mesh(new T.BoxGeometry(3.4,.4,3.4),ink),8,.2,0);for(let i=0;i<20;i++){const o=A(chip('tool',1.1,.5,.8,'#555555'),8+(rr(i)-.5)*3,.6+rr(i+4)*3,(rr(i+2)-.5)*3);o.rotation.set(rr(i)*3,rr(i+1)*3,0);}A(chip('TOO MANY TOOLS',3.6,.7,.2,'#E8261A','#fff',50),8,4.8,1.8);
 cam.position.set(lerp(-14,14,e(t)),lerp(6,8,e(t)),lerp(14,12,e(t)));cam.lookAt(0,2.4,0);
}
if(n==5){tag='GUARDRAILS';
 A(new T.Mesh(new T.BoxGeometry(3,2,3),M(0x333333)),-10,1,0);A(chip('READ ONLY',2.6,.7,.2,'#141414','#fff',70),-10,2.5,1.6);
 A(new T.Mesh(new T.BoxGeometry(.9,.8,.5),red),-10,2.4,2.6);A(new T.Mesh(new T.TorusGeometry(.35,.1,8,20,Math.PI),red),-10,3,2.6);
 [-1,1].forEach(s=>A(new T.Mesh(new T.BoxGeometry(.4,4.5,.4),steel),-4.5,2.25,s*1.8));A(chip('VALIDATE ARGS',3.2,.7,.2,'#141414','#fff',60),-4.5,5.2,0);
 A(new T.Mesh(new T.CylinderGeometry(1.6,1.8,.8,32),ink),1,.4,0);A(new T.Mesh(new T.CylinderGeometry(1.2,1.2,.5+(t>.5?-.2:0),32),red),1,1.1,0);A(chip('HUMAN APPROVAL',3.6,.7,.2,'#E8261A','#fff',60),1,3,0);
 for(let i=0;i<8;i++)A(chip('log '+(i+1),2.6,.35,1.6,'#f7f5ef','#141414',60),7,.3+i*.4,0);A(chip('LOG EVERYTHING',3.2,.7,.2,'#141414','#fff',60),7,4.2,0);
 [['STEPS',.5],['COST',.8],['TIME',.65]].forEach(([w,f],i)=>{const h=1+4*Math.min(1,t*1.5)*f;A(new T.Mesh(new T.BoxGeometry(1,h,1),i==1?red:ink),12+i*1.8,h/2,0);A(chip(w,1.5,.5,.2,'#f7f5ef','#141414',60),12+i*1.8,.5,1.1);});
 A(new T.Mesh(new T.BoxGeometry(5.4,.12,.3),red),13.8,5.3,0);
 const u=(t*1.2)%1;A(chip('act',1.2,.6,.7,'#E8261A','#fff',90),lerp(-12,12,u),.9+Math.sin(u*9)*.2,3.4);
 cam.position.set(lerp(-14,14,e(t)),lerp(6,9,e(t)),lerp(15,13,e(t)));cam.lookAt(1,2.2,0);
}
if(n==6){tag='MULTI-AGENT + FRAMEWORKS';
 ['PLAN','RESEARCH','WRITE','REVIEW'].forEach((w,i)=>{const a=i/4*Math.PI*2+t*.6;const x=Math.cos(a)*4.5-4,z=Math.sin(a)*4.5;A(new T.Mesh(new T.CylinderGeometry(1.1,1.3,.6,24),ink),x,.3,z);core(x,2,z,.8,t*7+i);A(chip(w,2.4,.6,.2,'#f7f5ef','#141414',60),x,3.6,z);});
 const tp=A(new T.Mesh(new T.TorusGeometry(4.5,.08,8,80),M(0x999999)),-4,.8,0);tp.rotation.x=Math.PI/2;
 A(chip('OVERHEAD',2.6,.6,.2,'#E8261A','#fff',60),-4,6,0);
 ['LANGCHAIN','LLAMAINDEX','AGENTS SDK','GOOGLE ADK'].forEach((w,i)=>{const h=1+i*.5;A(new T.Mesh(new T.BoxGeometry(3,h,3),i==3?red:ink),7+i*3.4,h/2,0);A(chip(w,2.8,.6,.2,'#f7f5ef','#141414',45),7+i*3.4,h+.6,1.6);});
 A(chip('CAN YOU SEE THE LOOP?',6,.8,.3,'#141414','#fff',34),3,7.2,-2);
 cam.position.set(lerp(-12,14,e(t)),lerp(8,9,e(t)),lerp(14,14,e(t)));cam.lookAt(3,2,0);
}
