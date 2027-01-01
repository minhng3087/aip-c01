// ---- On-page TOC: highlight the current section while scrolling, smooth-scroll on click ----
// Desktop (>= 1200px): fixed right column. Narrower screens: opened as a bottom sheet from the top bar.
const otl=document.getElementById('otl'), here=document.getElementById('here'), scrim=document.getElementById('scrim');
const totop=document.getElementById('totop'), prog=document.querySelector('#prog i');
const sheetMode=()=>matchMedia('(max-width:1199px)').matches;
let heads=[], links=[], grpOf=[], otlOn=null, otlLock=null, pageTitle='';
function buildOutline(art,p){
  heads = p.ch<0 ? [] : [...art.querySelectorAll('h2,h3')];
  links=[]; grpOf=[]; otlOn=null; otl.innerHTML='';
  pageTitle = p.ch<0 ? '全体目次' : p.no+'  '+p.title;
  closeSheet();
  if(heads.length<2){ otl.hidden=true; here.disabled=true; setHere(-1); return; }
  otl.hidden=false; here.disabled=false;
  const ttl=document.createElement('div'); ttl.className='ttl';
  ttl.innerHTML='<span>このページの目次</span><button type="button" aria-label="閉じる">✕</button>';
  ttl.querySelector('button').addEventListener('click',closeSheet);
  const list=document.createElement('div'); list.className='list';
  otl.append(ttl,list);
  let grp=null, subs=null, gi=-1;
  heads.forEach((h,k)=>{
    const a=document.createElement('a');
    a.href='#'+p.id+':'+k; a.dataset.k=k;
    const c=h.cloneNode(true), n=c.querySelector('.hn');
    if(n){ n.remove(); if(h.tagName==='H2'){ const s=document.createElement('span'); s.className='hn'; s.textContent=n.textContent; a.append(s); } }
    const t=document.createElement('span'); t.textContent=c.textContent.trim(); a.append(t);
    a.dataset.label=(n?n.textContent+'  ':'')+t.textContent;
    if(h.tagName==='H2' || !grp){
      grp=document.createElement('div'); grp.className='grp'; subs=null; gi++; list.append(grp);
      if(h.tagName==='H2'){ grp.append(a); links.push(a); grpOf.push(gi); return; }
    }
    if(!subs){ subs=document.createElement('div'); subs.className='subs'; grp.append(subs); }
    subs.append(a); links.push(a); grpOf.push(gi);
  });
  spy();
}
function setHere(k){
  const t=here.querySelector('.t'); t.textContent='';
  // The top bar shows the ## heading being read (or the page title above the first heading)
  let j=k; while(j>0 && heads[j].tagName!=='H2') j--;
  const label = j>=0 && links[j] ? links[j].dataset.label : pageTitle;
  const m=label.match(/^([\d.]+)\s+(.*)$/);
  if(m){ const b=document.createElement('b'); b.textContent=m[1]; t.append(b, m[2]); } else t.textContent=label;
}
function setOn(k){
  if(k===otlOn) return; otlOn=k;
  links.forEach((a,i)=>a.classList.toggle('on', i===k));
  const g=grpOf[Math.max(k,0)];
  otl.querySelectorAll('.grp').forEach((e,i)=>e.classList.toggle('cur', i===g));
  setHere(k);
  keepVisible();
}
function keepVisible(){
  const a=links[otlOn]; if(!a) return;
  const top=a.offsetTop, pad=sheetMode()?70:40;
  if(top < otl.scrollTop+pad || top > otl.scrollTop+otl.clientHeight-pad) otl.scrollTop = top - otl.clientHeight/3;
}
function spy(){
  const doc=document.documentElement, max=doc.scrollHeight-innerHeight;
  prog.style.width=(max>0?Math.min(100,scrollY/max*100):0)+'%';
  totop.classList.toggle('show', scrollY>600);
  if(otl.hidden || otlLock) return;  // keep the clicked item highlighted while smooth-scrolling
  const line=(sheetMode()?52:0)+120;
  let k=-1;
  for(let i=0;i<heads.length;i++){ if(heads[i].getBoundingClientRect().top<=line) k=i; else break; }
  if(max>0 && scrollY>=max-2) k=heads.length-1;  // at the bottom of the page, highlight the last heading
  setOn(k);
}
function openSheet(){ if(otl.hidden) return; otl.classList.add('open'); scrim.classList.add('show'); requestAnimationFrame(keepVisible); }
function closeSheet(){ otl.classList.remove('open'); if(!document.getElementById('side').classList.contains('open')) scrim.classList.remove('show'); }
let spyRaf=0;
window.addEventListener('scroll',()=>{
  if(otlLock){ clearTimeout(otlLock); otlLock=setTimeout(()=>{ otlLock=null; },150); }
  if(!spyRaf) spyRaf=requestAnimationFrame(()=>{ spyRaf=0; spy(); });
},{passive:true});
window.addEventListener('resize',()=>{ if(!sheetMode()) closeSheet(); });
otl.addEventListener('click',e=>{
  const a=e.target.closest('a'); if(!a) return;
  e.preventDefault();
  const k=+a.dataset.k;
  try{ history.replaceState(null,'',location.href.split('#')[0]+a.getAttribute('href')); }catch(_){}  // update the URL without re-rendering
  setOn(k); closeSheet();
  clearTimeout(otlLock); otlLock=setTimeout(()=>{ otlLock=null; },300);
  heads[k].scrollIntoView({behavior:'smooth', block:'start'});
});
here.addEventListener('click',openSheet);
scrim.addEventListener('click',()=>{ closeSheet(); document.getElementById('side').classList.remove('open'); scrim.classList.remove('show'); });
totop.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));
document.addEventListener('keydown',e=>{ if(e.key==='Escape'){ scrim.click(); } });
