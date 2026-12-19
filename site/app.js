(function(){
const C=window.COURSE, app=document.getElementById('app');
const all=C.sections.flatMap(s=>s.lessons);
const store={get(){try{return JSON.parse(localStorage.getItem('genai-progress')||'{}')}catch(e){return{}}},set(v){try{localStorage.setItem('genai-progress',JSON.stringify(v))}catch(e){}}};
const fmt=s=>Math.floor(s/60)+':'+String(Math.round(s%60)).padStart(2,'0');
const total=all.reduce((a,l)=>a+(l.dur||0),0);
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function progress(){const p=store.get();const n=all.filter(l=>p[l.id]&&p[l.id].done).length;document.getElementById('prog').textContent=n?`${n} of ${all.length} lessons done`:'';return n}
function landing(){
  document.title='GenAI Basics, a video course';
  const p=store.get();const resume=all.find(l=>!(p[l.id]&&p[l.id].done))||all[0];const started=Object.keys(p).length>0;
  app.innerHTML=`<section class="hero"><div class="wrap"><div>
   <div class="kicker">Free video course</div><h1>${esc(C.title)}</h1><p>${esc(C.subtitle)}</p>
   <div class="meta"><span>${all.filter(l=>l.src).length} video lessons</span><span>${Math.round(total/60)} min of video</span><span>By ${esc(C.author)}</span><span>Beginner friendly</span></div>
   <a class="btn" href="#/learn/${resume.id}">${started?'Continue learning':'Start learning'}</a></div>
   <div class="preview" onclick="location.hash='#/learn/${all[0].id}'"><video muted preload="metadata" playsinline src="${all[0].src}#t=6" style="width:100%;height:100%;object-fit:cover;display:block"></video><div class="play"><div class="playc"></div></div></div></div></section>
  <section class="sec"><div class="wrap"><div class="card"><h2>What you'll learn</h2><ul class="outs">${C.outcomes.map(o=>`<li>${esc(o)}</li>`).join('')}</ul></div></div></section>
  <section class="sec curr"><div class="wrap"><h2>Course content</h2><div style="color:var(--mut);margin:-8px 0 14px">${C.sections.length} sections · ${all.length} lessons · ${Math.round(total/60)} min</div>
  ${C.sections.map(s=>`<div class="s"><div class="sh"><span>${esc(s.title)}</span><span class="d">${s.lessons.length} lessons</span></div>${s.lessons.map(l=>`<a class="l" href="#/learn/${l.id}"><span class="num">${l.n}</span><span class="t">${esc(l.title)}</span><span class="d">${l.dur?fmt(l.dur):'read'}</span></a>`).join('')}</div>`).join('')}</div></section>
  <section class="sec"><div class="wrap"><div class="card"><h2>About this course</h2><p style="color:#cfd3dc;margin:0">Each video explains one chapter of the open <a href="${C.repo}" target="_blank" rel="noopener">genai-basics guide</a> with short 3D animations and narration. The written chapters and runnable Python examples are in the same repository, so you can read, then watch, then try the code.</p></div></div></section>`;
  progress();
}
function learn(id){
  const i=Math.max(0,all.findIndex(l=>l.id===id)),l=all[i];const p=store.get();
  document.title=`${l.title} | GenAI Basics`;
  const stage=l.src?`<div class="vwrap"><video id="v" controls playsinline preload="metadata" src="${l.src}#t=0.5"></video></div>`:`<div class="vwrap"><div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;height:100%;padding:24px;text-align:center;color:var(--mut)"><p style="margin:0">This chapter is written only for now. There is no video yet.</p><a class="btn" href="${C.repo}/blob/main/docs/${l.doc}" target="_blank" rel="noopener">Read chapter ${l.n} on GitHub</a></div></div>`;
  app.innerHTML=`<div class="learn"><div class="stage">${stage}
  <div class="below"><h2>${l.n}. ${esc(l.title)}</h2><div style="color:var(--mut);font-size:13px">${l.dur?fmt(l.dur):'Written chapter'} · ${esc(C.sections.find(s=>s.lessons.includes(l)).title)}</div>
  <div class="nav">${i>0?`<a class="btn ghost" href="#/learn/${all[i-1].id}">← Previous</a>`:''}${i<all.length-1?`<a class="btn" href="#/learn/${all[i+1].id}">Next lesson →</a>`:''}</div>
  <div class="tabs"><button class="on" data-t="o">Overview</button><button data-t="n">Chapter notes</button><button data-t="a">About</button></div>
  <div class="pane" id="pane"></div></div></div>
  <aside class="side"><h3>Course content</h3><div class="sbar"><i id="bar"></i></div>
  ${C.sections.map((s,si)=>`<div class="sside">Section ${si+1}: ${esc(s.title)}</div>${s.lessons.map(x=>`<a class="item ${x.id===l.id?'on':''} ${p[x.id]&&p[x.id].done?'done':''}" href="#/learn/${x.id}"><span class="chk"></span><span><div class="tt">${x.n}. ${esc(x.title)}</div><div class="dd">${x.dur?'▶ '+fmt(x.dur):'read'}</div></span></a>`).join('')}`).join('')}</aside></div>`;
  const tip=l.src?`<p style="color:var(--mut)">Tip: pause and replay scenes, and use the speed control (gear icon) if you want to go faster.</p>`:'';
  const panes={o:`<p>${esc(l.about)}</p>${tip}`,
   n:`<p>Read the full written chapter for this lesson, with examples and "check yourself" questions.</p><p><a class="btn" href="${C.repo}/blob/main/docs/${l.doc}" target="_blank" rel="noopener">Open chapter ${l.n} on GitHub</a></p>`,
   a:`<p>${esc(C.subtitle)}</p><p>Created by ${esc(C.author)}. Source: <a href="${C.repo}" target="_blank" rel="noopener">${C.repo.replace('https://','')}</a></p>`};
  const pane=document.getElementById('pane');pane.innerHTML=panes.o;
  document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tabs button').forEach(x=>x.classList.remove('on'));b.classList.add('on');pane.innerHTML=panes[b.dataset.t]});
  const v=document.getElementById('v');
  if(v){
  if(p[l.id]&&p[l.id].t&&!p[l.id].done)v.addEventListener('loadedmetadata',()=>{v.currentTime=p[l.id].t},{once:true});
  let last=0;
  v.addEventListener('timeupdate',()=>{const n=Date.now();if(n-last<2000)return;last=n;const q=store.get();q[l.id]=Object.assign(q[l.id]||{},{t:v.currentTime});store.set(q)});
  v.addEventListener('ended',()=>{const q=store.get();q[l.id]={done:true,t:0};store.set(q);progress();const it=document.querySelectorAll('.item')[i];it.classList.add('done');bar();if(i<all.length-1)location.hash='#/learn/'+all[i+1].id+'?auto=1'});
  if(/auto=1/.test(location.hash))v.play().catch(()=>{});
  }
  function bar(){const q=store.get();document.getElementById('bar').style.width=(all.filter(x=>q[x.id]&&q[x.id].done).length/all.length*100)+'%'}bar();progress();
  document.querySelector('.item.on').scrollIntoView({block:'nearest'});window.scrollTo(0,0);
}
function route(){const m=location.hash.match(/^#\/learn\/(ch\d+)/);m?learn(m[1]):landing()}
addEventListener('hashchange',route);route();
})();
