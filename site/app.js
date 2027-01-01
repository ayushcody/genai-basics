(function(){
const C=window.COURSE, app=document.getElementById('app');
const parts=C.parts;
const all=parts.flatMap(p=>p.chapters.map(c=>Object.assign({},c,{part:p})));
const byId={};all.forEach(c=>byId[c.id]=c);
const fmt=s=>Math.floor(s/60)+':'+String(Math.round(s%60)).padStart(2,'0');
const totalVideo=all.reduce((a,c)=>a+(c.dur||0),0);
const videoCount=all.filter(c=>c.video).length;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const store={get(){try{return JSON.parse(localStorage.getItem('genai-progress')||'{}')}catch(e){return{}}},set(v){try{localStorage.setItem('genai-progress',JSON.stringify(v))}catch(e){}}};
const watched=id=>{const st=store.get();return !!(st[id]&&st[id].done)};
const partDone=p=>{const st=store.get();if(st[p.id]&&st[p.id].done)return true;const v=p.chapters.filter(c=>c.video);return v.length>0&&v.every(c=>watched(c.id))};
const doneParts=()=>parts.filter(partDone).length;
const mins=p=>Math.round(p.chapters.filter(c=>c.video).reduce((a,c)=>a+c.dur,0)/60);
function progress(){const el=document.getElementById('prog');if(el)el.textContent=doneParts()?doneParts()+' of '+parts.length+' parts done':''}
function bar(){const el=document.getElementById('bar');if(el)el.style.width=(doneParts()/parts.length*100)+'%'}

function landing(){
  document.title='GenAI Basics, '+parts.length+' parts, '+all.length+' chapters';
  const next=parts.find(p=>!partDone(p))||parts[0];
  app.innerHTML=`<section class="hero"><div class="wrap"><div>
   <div class="kicker">Free course</div><h1>${esc(C.title)}</h1><p>${esc(C.subtitle)}</p>
   <div class="meta"><span>${parts.length} parts</span><span>${all.length} chapters</span><span>${videoCount} videos, ${Math.round(totalVideo/60)} min</span><span>By ${esc(C.author)}</span></div>
   <a class="btn" href="#/learn/${next.id}">${doneParts()?'Continue with':'Start with'} part ${next.n}</a></div>
   <div class="preview" onclick="location.hash='#/learn/${parts[0].id}'"><video muted preload="metadata" playsinline src="${all[0].video}#t=6" style="width:100%;height:100%;object-fit:cover;display:block"></video><div class="play"><div class="playc"></div></div></div></div></section>
  <section class="sec"><div class="wrap"><div class="card"><h2>What you'll learn</h2><ul class="outs">${C.outcomes.map(o=>`<li>${esc(o)}</li>`).join('')}</ul></div></div></section>
  <section class="sec curr"><div class="wrap"><h2>Course content</h2><div style="color:var(--mut);margin:-8px 0 14px">${parts.length} documents, ${all.length} chapters, ${videoCount} video lessons</div>
  ${parts.map(p=>`<a class="l big" href="#/learn/${p.id}"><span class="num">${p.n}</span><span class="t"><b>${esc(p.title)}</b><div class="dd">${esc(p.blurb)}</div></span><span class="d">${p.chapters.length} chapters${mins(p)?' · '+mins(p)+' min video':''}</span></a>`).join('')}</div></section>
  <section class="sec"><div class="wrap"><div class="card"><h2>About this course</h2><p style="color:#cfd3dc;margin:0">The guide is ${parts.length} documents, one per part, and every chapter keeps its number, so chapter 20 is still chapter 20. Chapters 1 to 16 each have a short narrated video; every chapter has runnable Python in the same repository, so you can read, watch, then try the code.</p></div></div></section>`;
  progress();
}

function learn(pid,chid){
  const part=parts.find(p=>p.id===pid)||parts[0];
  const cur=(chid&&byId[chid]&&byId[chid].part===part)?byId[chid]:(part.chapters.find(c=>c.video)||part.chapters[0]);
  document.title=`Part ${part.n}: ${part.title} | GenAI Basics`;
  const idx=part.chapters.indexOf(cur);
  const prev=part.chapters[idx-1], next=part.chapters[idx+1];
  const hasVideo=part.chapters.some(c=>c.video);
  const stage=!hasVideo?'':cur.video
    ?`<div class="vwrap"><video id="v" controls playsinline preload="metadata" src="${cur.video}"></video></div>`
    :`<div class="vwrap"><div class="written"><p><b>Chapter ${cur.n} is written only.</b> The other chapters in this part have a video; this one does not.</p><a class="btn" href="${C.repo}/blob/main/docs/${part.doc}#${cur.id}" target="_blank" rel="noopener">Open chapter ${cur.n} on GitHub</a></div></div>`;
  app.innerHTML=`<div class="learn">
   <aside class="side"><h3>Course content</h3><div class="sbar"><i id="bar"></i></div>
    ${parts.map(p=>`<a class="pitem ${p.id===part.id?'on':''}" href="#/learn/${p.id}"><span class="pn">${p.n}</span>${esc(p.title)}<span class="pd">${p.chapters.length}</span></a>
      ${p.id===part.id?p.chapters.map(c=>`<a class="item ${c.id===cur.id?'on':''} ${watched(c.id)?'done':''}" href="#/learn/${p.id}/${c.id}"><span class="chk"></span><span><div class="tt">${c.n}. ${esc(c.title)}</div><div class="dd">${c.video?'▶ '+fmt(c.dur):'read'}</div></span></a>`).join(''):''}`).join('')}
   </aside>
   <div class="stage">${stage}
    <div class="below">
     <div class="crumb">Part ${part.n} · ${esc(part.title)}${cur.video?' · chapter '+cur.n:''}</div>
     <h2>${cur.video?cur.n+'. '+esc(cur.title):'Part '+part.n+': '+esc(part.title)}</h2>
     <div class="sub">${part.chapters.length} chapters${mins(part)?' · '+mins(part)+' min of video':''} · <a href="${C.repo}/blob/main/docs/${part.doc}" target="_blank" rel="noopener">document on GitHub</a></div>
     <div class="nav">${prev?`<a class="btn ghost" href="#/learn/${part.id}/${prev.id}">← ${prev.n}. ${esc(prev.title)}</a>`:''}${next?`<a class="btn ghost" href="#/learn/${part.id}/${next.id}">${next.n}. ${esc(next.title)} →</a>`:''}<button class="btn ghost" id="mark">${partDone(part)?'Done ✓':'Mark this part as done'}</button></div>
     <div class="tabs"><button class="on" data-t="read">Read part ${part.n}</button><button data-t="ch">Chapters</button><button data-t="a">About</button></div>
     <div class="pane" id="pane"></div>
    </div></div></div>`;

  const pane=document.getElementById('pane');
  let doc=null;
  const chapterList=part.chapters.map(c=>`<a class="crow" href="#/learn/${part.id}/${c.id}"><span class="cn">${c.n}</span><span><b>${esc(c.title)}</b><div class="dd">${esc(c.dek)}</div></span><span class="cd">${c.video?fmt(c.dur):'read'}</span></a>`).join('');
  const panes={ch:`<div class="chlist">${chapterList}</div>`,
   a:`<p>${esc(C.subtitle)}</p><p>This part is one document: <a href="${C.repo}/blob/main/docs/${part.doc}" target="_blank" rel="noopener">docs/${part.doc}</a>, chapters ${part.chapters[0].n} to ${part.chapters[part.chapters.length-1].n}. Every chapter keeps its anchor, so <code>${part.doc}#${part.chapters[0].id}</code> lands on chapter ${part.chapters[0].n}.</p><p>Created by ${esc(C.author)}. Source: <a href="${C.repo}" target="_blank" rel="noopener">${C.repo.replace('https://','')}</a></p>`};
  function paintDoc(){
    pane.innerHTML='<div class="md">'+doc+'</div>';
    pane.querySelectorAll('a[data-video]').forEach(a=>a.onclick=e=>{e.preventDefault();const c=byId[a.dataset.video];if(c)location.hash='#/learn/'+c.part.id+'/'+c.id});
    pane.querySelectorAll('a[href^="#ch"]').forEach(a=>a.onclick=e=>{e.preventDefault();const el=document.getElementById(a.getAttribute('href').slice(1));if(el)el.scrollIntoView({behavior:'smooth',block:'start'})});
    if(chid){const el=document.getElementById(chid);if(el)setTimeout(()=>el.scrollIntoView({block:'start'}),30)}
  }
  function show(t){
    document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x.dataset.t===t));
    const st=document.querySelector('.stage');if(st)st.classList.toggle('reading',t==='read');
    if(t==='read'){
      if(doc){paintDoc();return}
      pane.innerHTML='<p class="loading">Loading part '+part.n+'…</p>';
      fetch('/site/lessons/'+part.id+'.html').then(r=>r.ok?r.text():Promise.reject()).then(h=>{doc=h;paintDoc()})
        .catch(()=>{pane.innerHTML='<p>Could not load the text here. <a href="'+C.repo+'/blob/main/docs/'+part.doc+'" target="_blank" rel="noopener">Read part '+part.n+' on GitHub</a>.</p>'});
    } else pane.innerHTML=panes[t];
  }
  document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>show(b.dataset.t));
  show('read');

  document.getElementById('mark').onclick=()=>{const st=store.get();st[part.id]={done:!partDone(part)};store.set(st);document.getElementById('mark').textContent=partDone(part)?'Done ✓':'Mark this part as done';progress();bar()};

  const v=document.getElementById('v');
  if(v){
    if(watched(cur.id))v.addEventListener('loadedmetadata',()=>{v.currentTime=0},{once:true});
    v.addEventListener('ended',()=>{
      const st=store.get();st[cur.id]={done:true};store.set(st);progress();
      const nx=part.chapters[part.chapters.indexOf(cur)+1];
      if(nx)location.hash='#/learn/'+part.id+'/'+nx.id+'?auto=1';
      else{const np=parts[parts.indexOf(part)+1];if(np)location.hash='#/learn/'+np.id+'?auto=1'}
    });
    if(/auto=1/.test(location.hash))v.play().catch(()=>{});
  }
  bar();progress();
  const on=document.querySelector('.side .item.on');if(on)on.scrollIntoView({block:'nearest'});
  if(!chid)window.scrollTo(0,0);
}

function route(){
  let m=location.hash.match(/^#\/learn\/(p\d)(?:\/(ch\d+))?/);
  if(m)return learn(m[1],m[2]);
  m=location.hash.match(/^#\/learn\/(ch\d+)/);          // old per-chapter links
  if(m&&byId[m[1]]){location.replace('#/learn/'+byId[m[1]].part.id+'/'+m[1]);return}
  landing();
}
addEventListener('hashchange',route);route();
})();
