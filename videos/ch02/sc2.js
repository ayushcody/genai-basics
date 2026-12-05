if(n==1){tag='PROMPT ANATOMY';
 const parts=[['SYSTEM','#141414'],['CONTEXT','#555555'],['TASK','#E8261A'],['FORMAT','#141414'],['EXAMPLES','#555555']];
 A(new T.Mesh(new T.BoxGeometry(14,.6,5),ink),0,.3,0);
 parts.forEach(([w,c],i)=>{const x=-5.6+i*2.8;A(new T.Mesh(new T.BoxGeometry(2.5,.3,3.6),M(0x333333)),x,.75,0);
  const u=Math.min(1,Math.max(0,t*1.6-i*.22));const y=lerp(9+i*.6,1.9,e(u));const b=A(chip(w,2.4,2.2,2.8,c,'#fff',70),x,y,lerp(-6,0,e(u)));b.rotation.y=(1-e(u))*.8;});
 const core=A(new T.Mesh(new T.IcosahedronGeometry(1.6,2),M(0xE8261A,{roughness:.15,metalness:.6})),0,6+Math.sin(t*6)*.15,-5);
 A(new T.Mesh(new T.IcosahedronGeometry(2,1),new T.MeshBasicMaterial({color:0x141414,wireframe:true})),0,6,-5);
 tube([[-5.6,3.2,0],[0,5,-2.5],[0,6,-4]],M(0x999999),.04);tube([[5.6,3.2,0],[0,5,-2.5]],M(0x999999),.04);
 cam.position.set(lerp(-9,9,e(t)),lerp(6,9,e(t)),lerp(17,15,e(t)));cam.lookAt(0,3.5,-1);
}
if(n==2){tag='ZERO-SHOT / FEW-SHOT';
 [[-4.5,false],[4.5,true]].forEach(([z,few])=>{A(new T.Mesh(new T.BoxGeometry(30,.2,2.8),M(0x2a2a2a)),0,.1,z);
  A(new T.Mesh(new T.BoxGeometry(2.6,3.2,3.4),few?red:ink),0,1.7,z);
  A(chip(few?'FEW-SHOT':'ZERO-SHOT',2.4,.7,.2,few?'#E8261A':'#141414','#fff',70),0,3.6,z+1.8);
  const k=few?3:1;
  for(let i=0;i<k;i++){const x=-12+i*2.1;A(chip('In',1.3,.7,.8,'#f7f5ef','#141414',100),x,.7,z);A(chip('Out',1.3,.7,.8,'#E8261A','#fff',100),x+1,.7,z);}
  for(let i=0;i<7;i++){const u=((i/7)+t*.5)%1;const xo=4+u*9;
   const o=A(chip('',1.4,.8,.9,few?'#E8261A':(i%2?'#555555':'#141414')),xo,.8+(few?0:Math.abs(Math.sin(i*2.3))*1.6),z+(few?0:Math.sin(i*3.7)*1.1));o.rotation.y=few?0:Math.sin(i*5)*.9;o.rotation.z=few?0:Math.sin(i*2)*.5;
   A(chip('',1.2,.7,.8,'#f7f5ef','#141414'),-9+u*6.5,.7,z);}});
 cam.position.set(lerp(-14,10,e(t)),lerp(6,8,e(t)),lerp(14,16,e(t)));cam.lookAt(1,1.4,0);
}
if(n==3){tag='DELIMITERS';
 const g=A(new T.Mesh(new T.BoxGeometry(9,4.2,5),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.2,roughness:0,metalness:0})),3,2.2,0);g.castShadow=false;
 [-1,1].forEach(s=>{const x=3+s*5.3;const a=A(new T.Mesh(new T.BoxGeometry(.5,2.4,.5),red),x+s*.5,2.9,0);a.rotation.z=s*.6;const b=A(new T.Mesh(new T.BoxGeometry(.5,2.4,.5),red),x+s*.5,1.3,0);b.rotation.z=-s*.6;});
 for(let i=0;i<10;i++)A(chip('',1.3,.7,.8,i%3?'#555555':'#141414'),3-3.4+(i%5)*1.7,1+Math.floor(i/5)*1.6+.6,Math.sin(i)*1.2);
 A(chip('<article>',3.4,.8,.3,'#E8261A','#fff',90),3,4.8,2.6);
 ['Summarize','in','2','sentences'].forEach((w,i)=>A(chip(w,i==0?3:1.6,.8,.8,'#141414','#fff',90),-11+i*3.2+(i>0?1:0),.6,3.6));
 const u=(t*1.4)%1;const ix=lerp(14,7,Math.min(1,u*1.2)),iy=3+Math.sin(u*8)*.4;A(chip('IGNORE',2.4,.8,.8,'#E8261A','#fff',80),ix+(u>.8?(u-.8)*6:0),iy,-1.5);
 cam.position.set(lerp(-10,12,e(t)),lerp(5,7,e(t)),lerp(16,14,e(t)));cam.lookAt(3,2.2,0);
}
if(n==4){tag='STRUCTURED OUTPUT';
 A(new T.Mesh(new T.BoxGeometry(5,5,5),ink),0,2.6,0);
 ['name','date','amount'].forEach((k,i)=>{A(new T.Mesh(new T.BoxGeometry(5.2,.8,1.2),M(0x777777)),0,1.2+i*1.5,0);A(chip(k,1.8,.6,.2,'#f7f5ef','#141414',100),-1.4,1.2+i*1.5,2.6);});
 for(let i=0;i<6;i++){const u=((i/6)+t*.7)%1;A(new T.Mesh(new T.SphereGeometry(.4,16,12),M(0x555555)),-12+u*9.5,1.2+Math.sin(u*6+i)*.6,Math.sin(i*4)*1.4);}
 [0,1,2].forEach(i=>{const u=Math.min(1,Math.max(0,t*1.5-i*.15));A(chip(['"name"','"date"','"amount"'][i],2.6,.9,.9,'#E8261A','#fff',80),lerp(3,7.5,e(u)),2.6-i*1.3+.4,0);});
 const gate=new T.Group();[-3,3].forEach(z=>{const p=new T.Mesh(new T.BoxGeometry(.5,6,.5),steel);p.position.set(10,3,z);p.castShadow=true;gate.add(p)});const bar=new T.Mesh(new T.BoxGeometry(.5,.5,6.5),steel);bar.position.set(10,6,0);gate.add(bar);sc.add(gate);
 A(chip('VALID',2.4,.8,.3,'#141414','#fff',100),10,7.2,0);
 const bad=A(chip('{ oops',2,.8,.8,'#555555','#fff',80),11+Math.min(1,t*1.3)*2,.8,-4+t*1.5);bad.rotation.y=t*3;
 cam.position.set(lerp(-6,8,e(t)),lerp(5,7,e(t)),lerp(16,17,e(t)));cam.lookAt(3,2.5,0);
}
if(n==5){tag='ITERATION LOOP';
 const tr=A(new T.Mesh(new T.TorusGeometry(6,.25,16,100),steel),0,2.2,0);tr.rotation.x=Math.PI/2;
 ['WRITE','RUN','FIND PATTERN','FIX','REPEAT'].forEach((w,i)=>{const a=i/5*Math.PI*2+Math.PI/2;const x=Math.cos(a)*6,z=Math.sin(a)*6;A(new T.Mesh(new T.CylinderGeometry(1.3,1.5,.6,32),i==Math.floor(t*5)%5?red:ink),x,.3,z);A(chip(w,2.8,.7,.2,'#f7f5ef','#141414',70),x,1.6,z+(z>0?1.8:-1.8));});
 const a=t*Math.PI*2*2+Math.PI/2;const p=A(chip('PROMPT',1.6,.8,.8,'#E8261A','#fff',70),Math.cos(a)*6,2.8,Math.sin(a)*6);p.rotation.y=-a;
 for(let i=0;i<8;i++){if(i/8>t+.1)continue;A(chip('v'+(i+1),2.4,.45,1.8,i==7||i/8>t-.13?'#E8261A':'#141414','#fff',80),11,.3+i*.55,0);}
 cam.position.set(lerp(-9,9,e(t)),lerp(16,13,e(t)),lerp(19,20,e(t)));cam.lookAt(3,1,0);
}
if(n==6){tag='FAILURE MODES';
 for(let i=0;i<90;i++){const o=A(chip('',1.3,.7,.9,i%7?'#555555':'#141414'),-9+(rr(i)-.5)*7,.4+rr(i+3)*3.2*(1-Math.abs(rr(i)-.5)),(rr(i+9)-.5)*5);o.rotation.set(rr(i+1)*3,rr(i+2)*3,0);}
 A(chip('TASK',2.4,.9,.9,'#E8261A','#fff',90),-9,.6,0);
 for(let i=0;i<14;i++){const f=Math.min(1,t*1.2);const c=A(chip('',.8,.5,.5,'#141414'),-1+Math.sin(i*2)*(.4+f*3),2+Math.cos(i*3)*(.4+f*2)+f*1.2,Math.sin(i*5)*(.4+f*3));c.rotation.set(i,i*2,0);}
 A(chip('"make it better"',4.2,.9,.4,'#f7f5ef','#141414',60),-1,.6,2.8);
 A(new T.Mesh(new T.BoxGeometry(3,.4,3),ink),7,.2,0);A(new T.Mesh(new T.BoxGeometry(2.4,.2,2.4),M(0xcccccc)),7,.5,0);
 A(chip('NO FILE',2.6,.8,.3,'#E8261A','#fff',70),7,2.2,0).rotation.y=Math.sin(t*6)*.2;
 const ru=A(new T.Mesh(new T.TorusKnotGeometry(1.2,.3,100,12),red),13,2.4,0);ru.rotation.set(t*4,t*3,0);
 cam.position.set(lerp(-16,10,e(t)),lerp(6,9,e(t)),lerp(19,20,e(t)));cam.lookAt(2,1.5,0);
}
