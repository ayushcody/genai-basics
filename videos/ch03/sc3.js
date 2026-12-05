if(n==1){tag='THE PROBLEM';
 A(new T.Mesh(new T.CylinderGeometry(2.4,2.8,1,40),ink),0,.5,0);
 const core=A(new T.Mesh(new T.IcosahedronGeometry(1.8,2),M(0xE8261A,{roughness:.15,metalness:.6})),0,3.2,0);core.rotation.y=t*4;
 A(new T.Mesh(new T.IcosahedronGeometry(2.3,1),new T.MeshBasicMaterial({color:0x141414,wireframe:true})),0,3.2,0).rotation.y=-t*3;
 A(chip('TRAINING DATA',4.6,.9,.3,'#141414','#fff',60),0,5.8,0);
 for(let i=0;i<30;i++)A(chip('',1.1,.6,.8,i%4?'#555555':'#141414'),-5+(i%10)*1.2,.4+Math.floor(i/10)*.7,-5);
 const g=A(new T.Mesh(new T.BoxGeometry(.2,5,8),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.25,roughness:0})),6,2.5,0);g.castShadow=false;
 ['WIKI','NOTES','POLICY'].forEach((w,i)=>A(chip(w,2.6,1.8,.3,'#f7f5ef','#141414',90),9.5,1+i*.2,-2.6+i*2.6).rotation.y=-.5);
 for(let i=0;i<5;i++){const u=((t*1.5+i/5)%1);A(chip('?!',1,.8,.8,'#E8261A','#fff',100),-2-u*8,3.2+u*3+Math.sin(i)*1,Math.sin(i*3)*3);}
 const k=Math.max(0,(t-.5)*2);for(let i=0;i<6;i++){const u=Math.min(1,Math.max(0,k*1.4-i*.12));if(u>0&&u<1)A(chip('',1,.6,.7,'#141414'),lerp(9,1.4,u),lerp(1.5,3.4,u)+Math.sin(u*3.14)*2,lerp(-2+i*.7,0,u));}
 cam.position.set(lerp(-12,6,e(t)),lerp(5,8,e(t)),lerp(16,15,e(t)));cam.lookAt(2,2.8,0);
}
if(n==2){tag='INGEST + CHUNK';
 A(new T.Mesh(new T.BoxGeometry(9,.6,3.2),wh),-8,1,0);for(let i=0;i<12;i++)A(new T.Mesh(new T.BoxGeometry(8,.05,.12),ink),-8,1.33,-1.2+i*.22);
 A(chip('PDF',1.6,.5,.3,'#E8261A','#fff',100),-12,1.4,0);
 A(new T.Mesh(new T.BoxGeometry(34,.3,3.6),M(0x2a2a2a)),0,.15,0);
 [-1,1].forEach(s=>A(new T.Mesh(new T.BoxGeometry(.4,6,.4),steel),-3,3,s*2.4));A(new T.Mesh(new T.BoxGeometry(.4,.4,5.2),steel),-3,6,0);
 A(new T.Mesh(new T.BoxGeometry(.15,2.6,3.4),red),-3,2.6+Math.abs(Math.sin(t*30))*1.8,0);
 for(let i=0;i<8;i++){const u=Math.min(1,Math.max(0,t*1.6-i*.12));const px=-3+(u>0?(u*14):0)-i*1.6;if(u<=0)continue;
  A(chip('chunk '+(i+1),1.7,.9,2.6,i%2?'#555555':'#141414','#fff',70),Math.min(11,px),.8+Math.min(.4,u*3)*.5,0);
  A(new T.Mesh(new T.BoxGeometry(.3,.95,2.7),new T.MeshStandardMaterial({color:0xE8261A,transparent:true,opacity:.7})),Math.min(11,px)+.85,.8+Math.min(.4,u*3)*.5,0);}
 A(chip('+ OVERLAP',2.6,.7,.2,'#E8261A','#fff',70),8,3.2,0);
 cam.position.set(lerp(-14,10,e(t)),lerp(5,9,e(t)),lerp(13,12,e(t)));cam.lookAt(0,1.4,0);
}
if(n==3){tag='EMBED + STORE';
 A(new T.Mesh(new T.BoxGeometry(3,3,3.4),ink),-8,1.5,0);const ring=A(new T.Mesh(new T.TorusGeometry(2.1,.2,12,40),red),-8,1.5,0);ring.rotation.y=Math.PI/2;ring.rotation.x=t*10;
 A(chip('EMBED',2.4,.7,.2,'#E8261A','#fff',80),-8,3.4,1.8);
 const cyl=A(new T.Mesh(new T.CylinderGeometry(5,5,6,48,1,true),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.18,side:T.DoubleSide,roughness:0})),6,3,0);cyl.castShadow=false;
 A(new T.Mesh(new T.CylinderGeometry(5.2,5.2,.4,48),ink),6,.2,0);A(new T.Mesh(new T.CylinderGeometry(5.2,5.2,.4,48),ink),6,6,0);
 A(chip('VECTOR DB',3.4,.7,.2,'#141414','#fff',80),6,7,0);
 const ctr=[[-2,2.5,1],[2,4,-1.5],[1,1.8,2.5]];
 for(let i=0;i<36;i++){const c=ctr[i%3];const u=Math.min(1,Math.max(0,t*1.5-i*.015));const tx=6+c[0]+(rr(i)-.5)*2,ty=c[1]+(rr(i+7)-.5)*1.4,tz=c[2]+(rr(i+3)-.5)*2;
  A(new T.Mesh(new T.SphereGeometry(.25,16,12),M(i%3==0?0xE8261A:(i%3==1?0x141414:0x777777))),lerp(-5,tx,e(u)),lerp(1.5,ty,e(u))+Math.sin(u*3.14)*1.2,lerp(0,tz,e(u)));}
 A(chip('+ SOURCE  PAGE  DATE',4.4,.6,.2,'#f7f5ef','#141414',60),6,.1,3.6);
 cam.position.set(lerp(-12,16,e(t)),lerp(6,9,e(t)),lerp(15,13,e(t)));cam.lookAt(0,3,0);
}
if(n==4){tag='RETRIEVE';
 const ctr=[[-2.5,1.5,0],[3,3.5,-2],[0,1,3.5]];
 const q=[-1.8,2.2,.4];
 for(let i=0;i<45;i++){const c=ctr[i%3];const x=c[0]+(rr(i)-.5)*3,y=c[1]+(rr(i+7)-.5)*2+1,z=c[2]+(rr(i+3)-.5)*3;
  const d=Math.hypot(x-q[0],y-q[1],z-q[2]);const hit=d<2.4&&t>.35;
  A(new T.Mesh(new T.SphereGeometry(hit?.4:.25,16,12),hit?red:M(0x555555)),x,y+(hit?Math.sin(t*8+i)*.1:0),z);}
 const qs=A(new T.Mesh(new T.SphereGeometry(.45,24,16),M(0x141414,{emissive:0x333333})),lerp(-10,q[0],e(Math.min(1,t*2))),lerp(6,q[1],e(Math.min(1,t*2))),q[2]);
 A(chip('QUESTION',2.2,.6,.2,'#141414','#fff',70),qs.position.x,qs.position.y+.9,qs.position.z);
 const sh=A(new T.Mesh(new T.SphereGeometry(2.4,32,24),new T.MeshBasicMaterial({color:0xE8261A,transparent:true,opacity:.12})),q[0],q[1],q[2]);sh.scale.setScalar(Math.min(1,Math.max(0,(t-.3)*3)));sh.castShadow=false;
 A(new T.Mesh(new T.BoxGeometry(8,.3,3),ink),9,1,0);['k=3','TOP-K'].forEach((w,i)=>A(chip(w,2,.6,.2,'#E8261A','#fff',80),9+(i?2:-2),3.2,1.8));
 for(let i=0;i<3;i++){const u=Math.min(1,Math.max(0,(t-.6)*2.4-i*.15));A(chip('chunk',1.8,.8,1.6,'#E8261A','#fff',70),lerp(-1.5,6.8+i*2,e(u)),lerp(2.2,1.6,e(u))+Math.sin(u*3.14)*2,lerp(.4,0,e(u)));}
 [-1,1].forEach(s=>A(new T.Mesh(new T.BoxGeometry(.4,4,.4),steel),4.6,2.3,s*1.8));A(chip('RERANK',2.2,.6,.2,'#141414','#fff',70),4.6,4.8,0);
 cam.position.set(lerp(-9,12,e(t)),lerp(8,9,e(t)),lerp(14,13,e(t)));cam.lookAt(2,2.2,0);
}
if(n==5){tag='AUGMENT + GENERATE';
 A(new T.Mesh(new T.BoxGeometry(16,.3,3),M(0x2a2a2a)),-4,.15,0);
 [['CONTEXT','#E8261A'],['CONTEXT','#E8261A'],['CONTEXT','#E8261A'],['ANSWER ONLY FROM CONTEXT','#141414'],['QUESTION','#555555']].forEach((w,i)=>{const u=Math.min(1,Math.max(0,t*1.6-i*.14));const wd=i==3?5:2.2;const x=-10+[0,2.4,4.8,8.2,12][i]+(i==3?1.2:0);
  A(chip(w[0],wd,1.2,2.2,w[1],'#fff',i==3?50:80),x,lerp(8,.9,e(u)),lerp(-4,0,e(u)));});
 const core=A(new T.Mesh(new T.IcosahedronGeometry(2.2,2),M(0xE8261A,{roughness:.15,metalness:.6})),11,3,0);core.rotation.y=t*6;core.rotation.x=t*3;
 A(new T.Mesh(new T.IcosahedronGeometry(2.8,1),new T.MeshBasicMaterial({color:0x141414,wireframe:true})),11,3,0).rotation.y=-t*3;
 const u=Math.min(1,Math.max(0,(t-.6)*2.5));A(chip('GROUNDED ANSWER',4.2,1.2,.6,'#f7f5ef','#141414',60),lerp(11,17,e(u)),lerp(3,1.4,e(u)),0);
 A(chip('[1] source.pdf p4',3.4,.6,.4,'#E8261A','#fff',50),lerp(11,17,e(u)),lerp(3,.2,e(u))+.1,1.2);
 tube([[-1,.9,0],[4,2,0],[8.8,3,0]],M(0x999999),.05);
 cam.position.set(lerp(-6,16,e(t)),lerp(6,7,e(t)),lerp(13,12,e(t)));cam.lookAt(6,2.2,0);
}
if(n==6){tag='FAILURES + RAG VS FINE-TUNING';
 [['NOTHING RETRIEVED',0],['WRONG CHUNKS',1],['STUFFED',2],['STALE',3]].forEach(([w,i])=>{const x=-10+i*5;
  A(new T.Mesh(new T.BoxGeometry(3.4,.4,3.4),ink),x,.2,0);
  if(i==0)A(new T.Mesh(new T.BoxGeometry(2.6,.2,2.6),M(0xcccccc)),x,.5,0);
  if(i==1){for(let k=0;k<4;k++)A(chip('',1.2,.6,.9,k==3?'#E8261A':'#555555'),x-1+k*.7,.8+k*.2,Math.sin(k)*.6);}
  if(i==2){for(let k=0;k<26;k++){const o=A(chip('',1,.5,.8,'#555555'),x+(rr(k)-.5)*2.6,.6+rr(k+4)*3,(rr(k+2)-.5)*2.6);o.rotation.set(rr(k)*3,rr(k+1)*3,0);}}
  if(i==3){A(chip('v1 2019',2.6,1.2,.4,'#777777','#fff',70),x,1.2,0).rotation.z=.15;}
  A(chip(w,3.2,.7,.2,'#E8261A','#fff',50),x,5,1.8);});
 A(new T.Mesh(new T.BoxGeometry(12,.3,3),M(0x2a2a2a)),10,.15,-7);
 A(chip('RAG: KNOWLEDGE',4,.9,.4,'#E8261A','#fff',50),7,1.2,-5.3);A(chip('FINE-TUNE: STYLE',4.4,.9,.4,'#141414','#fff',50),12.4,1.2,-5.3);
 const u=(t*1.2)%1;A(chip('',1,.6,.7,'#E8261A'),lerp(3,9,u),.8,-7);
 cam.position.set(lerp(-16,12,e(t)),lerp(6,8,e(t)),lerp(14,10,e(t)));cam.lookAt(0,2,-2);
}
