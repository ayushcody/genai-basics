const core=(x,y,z,s=1.2,rot=0)=>{const c=A(new T.Mesh(new T.IcosahedronGeometry(s,2),M(0xE8261A,{roughness:.15,metalness:.6})),x,y,z);c.rotation.y=rot;const w=A(new T.Mesh(new T.IcosahedronGeometry(s*1.3,1),new T.MeshBasicMaterial({color:0x141414,wireframe:true})),x,y,z);w.rotation.y=-rot;return c;};
if(n==1){tag='GENERATIVE VS PREDICTIVE';
 // predictive: sorter with two outputs
 A(new T.Mesh(new T.BoxGeometry(3.4,3,3.4),ink),-8,1.5,0);A(chip('PREDICT',3,.7,.2,'#141414','#fff',70),-8,3.8,1.9);
 ['SPAM','NOT SPAM'].forEach((w,i)=>{A(new T.Mesh(new T.BoxGeometry(3,.3,2.2),M(0x333333)),-3,.15,-2+i*4);A(chip(w,2.6,.6,.2,'#f7f5ef','#141414',70),-3,1.4,-2+i*4+1.2);});
 for(let i=0;i<5;i++){const u=((i/5)+t*.6)%1;A(chip('',1.1,.6,.8,'#555555'),lerp(-14,-9.8,Math.min(1,u*2)),.7,0).visible=u<.5;const k=u>.5?(u-.5)*2:0;if(u>.5)A(chip('',1.1,.6,.8,i%2?'#141414':'#E8261A'),lerp(-6.5,-3,k),.7+.2,lerp(0,i%2?2:-2,k));}
 // generative: core emitting varied content
 A(new T.Mesh(new T.CylinderGeometry(2.2,2.5,.8,32),ink),7,.4,0);core(7,2.8,0,1.5,t*5);A(chip('GENERATE',3,.7,.2,'#E8261A','#fff',70),7,5.4,0);
 ['TEXT','IMAGE','CODE','AUDIO'].forEach((w,i)=>{const u=((i/4)+t*.5)%1;const a=i/4*Math.PI*2+t*1.5;A(chip(w,1.8,.7,.8,i%2?'#141414':'#E8261A','#fff',70),7+Math.cos(a)*(2+u*4),2.5+u*3,Math.sin(a)*(2+u*4));});
 cam.position.set(lerp(-10,14,e(t)),lerp(6,9,e(t)),lerp(15,13,e(t)));cam.lookAt(0,2.4,0);
}
if(n==2){tag='NEXT-TOKEN LOOP';
 const toks=['Un','believ','able','!'];
 toks.forEach((w,i)=>{const u=Math.min(1,Math.max(0,t*2-i*.3));A(chip(w,2,.9,.9,i==3?'#E8261A':'#141414','#fff',80),lerp(-12,-10+i*2.3,e(u)),lerp(4,.8,e(u)),0);});
 A(new T.Mesh(new T.BoxGeometry(11,.3,2.4),M(0x2a2a2a)),-7,.15,0);
 A(new T.Mesh(new T.CylinderGeometry(2.2,2.5,.8,32),ink),3,.4,0);core(3,2.8,0,1.5,t*8);
 // probability bars
 [.9,.5,.3,.15,.08].forEach((p,i)=>{const h=.4+p*3.6*(.8+.2*Math.sin(t*6+i));A(new T.Mesh(new T.BoxGeometry(.9,h,.9),i==0?red:ink),9+i*1.2,h/2,0);});
 A(chip('P(next token)',4.6,.7,.2,'#141414','#fff',60),11.4,4.6,0);
 const u=(t*1.4)%1;A(chip('tok',1.2,.7,.8,'#E8261A','#fff',70),lerp(5,-3,e(u)),lerp(4.5,1.2,e(u))+Math.sin(u*3.14)*2.5,lerp(3,0,e(u)));
 tube([[-1,1.2,3],[1,3.8,3.5],[7,5.5,3]],M(0x999999),.04);
 cam.position.set(lerp(-12,12,e(t)),lerp(6,8,e(t)),lerp(15,14,e(t)));cam.lookAt(2,2.2,0);
}
if(n==3){tag='TOKENS + CONTEXT + COST';
 const g=A(new T.Mesh(new T.BoxGeometry(10,5,4),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.2,roughness:0})),-3,2.6,0);g.castShadow=false;
 A(chip('CONTEXT WINDOW',4.8,.7,.2,'#141414','#fff',60),-3,5.8,2.1);
 const fill=Math.min(1,t*1.6);for(let i=0;i<40;i++){const k=i/40;if(k>fill+.05)continue;const over=t>.65&&i<(t-.65)*80;if(over)continue;A(chip('',1.1,.6,.9,i%5?'#555555':'#E8261A'),-7+(i%8)*1.15,.5+Math.floor(i/8)*.7,Math.sin(i)*.8);}
 if(t>.65)for(let i=0;i<4;i++)A(chip('',1.1,.6,.9,'#555555'),-9.5-i*1.2-(t-.65)*4,.4+Math.abs(Math.sin(t*12+i))*.4,i*.3);
 // coin stack price meter
 for(let i=0;i<10;i++){if(i/10>fill)continue;A(new T.Mesh(new T.CylinderGeometry(1.2,1.2,.3,32),i%2?red:ink),9,.2+i*.34,0);}
 A(chip('PRICE PER TOKEN',4,.7,.2,'#E8261A','#fff',50),9,5,0);
 cam.position.set(lerp(-12,12,e(t)),lerp(6,9,e(t)),lerp(15,14,e(t)));cam.lookAt(0,2.4,0);
}
if(n==4){tag='TEMPERATURE';
 const hot=e(Math.min(1,t*1.3));
 [-1,1].forEach(()=>0);
 const ps=[.9,.6,.4,.25,.15,.1];
 ps.forEach((p,i)=>{const flat=lerp(Math.pow(p,2.6),Math.pow(p,.45),hot);const h=.3+flat*5;A(new T.Mesh(new T.BoxGeometry(1.4,h,1.4),i==0?red:ink),-5+i*2,h/2,0);});
 A(chip('LOW TEMP: PREDICTABLE',5,.7,.2,'#141414','#fff',50),-4,7,0).visible=hot<.5;
 A(chip('HIGH TEMP: VARIETY',5,.7,.2,'#E8261A','#fff',50),-4,7,0).visible=hot>=.5;
 // dial knob
 A(new T.Mesh(new T.CylinderGeometry(2,2.2,.8,32),ink),9,.4,0);const kn=A(new T.Mesh(new T.CylinderGeometry(1.5,1.5,1,32),steel),9,1.2,0);
 const ptr=A(new T.Mesh(new T.BoxGeometry(.2,1.1,1.4),red),9+Math.sin(-2+hot*4)*.9,1.8,Math.cos(-2+hot*4)*.9);ptr.rotation.y=-(-2+hot*4);
 A(chip('TEMPERATURE',3.4,.7,.2,'#E8261A','#fff',60),9,3.6,0);
 const k2=Math.min(5,Math.floor(rr(Math.floor(t*6))*(1+hot*5)));const u=(t*2)%1;const land=.3+lerp(Math.pow(ps[k2],2.6),Math.pow(ps[k2],.45),hot)*5+.5;A(new T.Mesh(new T.SphereGeometry(.45,20,14),M(0x141414)),-5+k2*2,lerp(5.9,land,u*u),0);
 cam.position.set(lerp(-9,12,e(t)),lerp(6,8,e(t)),lerp(15,14,e(t)));cam.lookAt(2,3,0);
}
if(n==5){tag='HOW IT LEARNS';
 // three-stage line
 [['PRETRAIN',-9],['INSTRUCTION TUNE',-1],['PREFERENCE TUNE',7]].forEach(([w,x],i)=>{A(new T.Mesh(new T.BoxGeometry(5,.4,5),i==0?ink:M(0x333333)),x,.2,0);A(chip(w,4.4,.7,.2,i==2?'#E8261A':'#141414','#fff',50),x,5.6,0);
  const u=Math.min(1,Math.max(0,t*3-i));
  if(i==0)for(let k=0;k<30;k++)A(chip('',1,.5,.8,'#555555'),x-1.8+(k%6)*.75,.6+Math.floor(k/6)*.55,Math.sin(k)*.8*(1-u*.8));
  if(i==1)for(let k=0;k<4;k++)A(chip(k%2?'A':'Q',1,.8,.8,k%2?'#E8261A':'#f7f5ef',k%2?'#fff':'#141414',80),x-1.5+k*1,.6+u*1.5,0);
  if(i==2){A(new T.Mesh(new T.BoxGeometry(.9,1.4,.9),red),x-1,1.1,0);A(new T.Mesh(new T.BoxGeometry(.9,1.4,.9),ink),x+1,1.1,0).rotation.z=Math.PI;}
  core(x,3.2,0,.5+u*.9,t*6);});
 A(new T.Mesh(new T.BoxGeometry(.4,6,6),M(0xE8261A)),14,3,0);A(chip('KNOWLEDGE CUTOFF',4.6,.7,.2,'#141414','#fff',50),14,6.6,0);
 const k=(t*1.2)%1;A(chip('data',1.4,.7,.8,'#E8261A','#fff',70),lerp(-12,12,k),.9+Math.sin(k*9)*.3,3.5);
 cam.position.set(lerp(-14,14,e(t)),lerp(8,9,e(t)),lerp(15,15,e(t)));cam.lookAt(2,2.5,0);
}
if(n==6){tag='EMBEDDINGS';
 const ctr=[[-6,3,-1,'#E8261A','CAT'],[3,5,-2,'#141414','LAPTOP'],[-1,1.5,4,'#777777','BANK']];
 ctr.forEach(([x,y,z,c,w],ci)=>{for(let i=0;i<14;i++){const u=Math.min(1,Math.max(0,t*1.8-ci*.2-i*.01));A(new T.Mesh(new T.SphereGeometry(.28,16,12),M(parseInt(c.slice(1),16))),lerp(-14,x+(rr(i+ci*9)-.5)*3,e(u)),lerp(7,y+(rr(i+ci*5+3)-.5)*2,e(u)),lerp(0,z+(rr(i+ci*7+1)-.5)*3,e(u)));}A(chip(w,2,.6,.2,c,'#fff',70),x,y+2.4,z);});
 // similarity arrows between two near points
 tube([[-6,3,-1],[-4.5,3.5,0],[-3,2.4,-.5]],M(0xE8261A),.06);
 A(chip('COSINE SIMILARITY',4.6,.7,.2,'#141414','#fff',50),-4.5,6.3,0);
 // text in, vector out machine
 A(new T.Mesh(new T.BoxGeometry(3,2.6,3),ink),11,1.3,0);A(chip('EMBED',2.4,.6,.2,'#E8261A','#fff',70),11,3.3,1.6);
 const u=(t*1.3)%1;A(chip('text',1.4,.6,.8,'#f7f5ef','#141414',80),lerp(16,12.8,Math.min(1,u*2)),.8,0).visible=u<.5;
 cam.position.set(lerp(-12,14,e(t)),lerp(7,9,e(t)),lerp(15,14,e(t)));cam.lookAt(0,2.5,0);
}
