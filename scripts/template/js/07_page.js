// A header longer than about 8 full-width characters wraps, so it does not take the width its column's neighbours need.
// Short ones stay on one line: Japanese can break after any character, which would stack them vertically.
function wrapHeaders(art){
  art.querySelectorAll('th').forEach(th=>{
    const w=[...th.textContent.trim()].reduce((n,c)=>n+(c<'\u0100'?1:2),0);
    th.classList.toggle('wrap',w>16);
  });
}
let showRun=0, userMoved=false;
['wheel','touchmove','keydown','pointerdown'].forEach(t=>window.addEventListener(t,()=>{ userMoved=true; },{passive:true}));
async function show(i,sec){
  const run=++showRun; userMoved=false;
  cur=i; const p=PAGES[i];
  const dir = p.ch>=0 ? DATA.chapters[p.ch].dir : '';
  const art=document.getElementById('doc');
  art.className = p.ch<0 ? 'toc' : '';
  if(p.ch<0) renderToc(art); else { art.innerHTML = marked.parse(p.md); numberHeadings(art,p); wrapHeaders(art); lastDoc=p.id; }
  buildOutline(art,p);
  attachNotes(art,p);
  art.querySelectorAll('a[href]').forEach(a=>{
    const h=a.getAttribute('href');
    if(/^https?:/.test(h)){ a.target='_blank'; a.rel='noopener'; return; }
    if(h.startsWith('#')) return;
    const m=h.split('#')[0].match(/^(.*?)(?::(\d+))?$/);
    const path=m[1];
    const id = (path in byId) ? path : (dir+'/'+path);
    if(id in byId) a.setAttribute('href','#'+id+(m[2]!=null?':'+m[2]:''));
  });
  if(p.ch>=0 && terms.length) markIn(art,terms);
  tableTools(art);
  const crumb=document.getElementById('crumb');
  crumb.innerHTML='';
  if(p.ch>=0){
    const c=DATA.chapters[p.ch];
    const a1=document.createElement('a'); a1.href='#'; a1.textContent='全体目次';
    const a2=document.createElement('a'); a2.href='#:'+p.ch; a2.textContent=(p.ch+1)+'. '+c.name;
    crumb.append(a1,' / ',a2);
  }
  document.title = p.title;
  const pg=document.getElementById('pager'); pg.innerHTML='';
  const link=(j,cls,label)=>{ const a=document.createElement('a'); if(cls)a.className=cls; a.href='#'+PAGES[j].id;
    a.innerHTML='<small>'+label+'</small>'; a.append(PAGES[j].title); return a; };
  pg.append(i>0 ? link(i-1,'','← 前へ') : document.createElement('span'));
  if(i<PAGES.length-1) pg.append(link(i+1,'next','次へ →'));
  markActive();
  scrollToSec(sec);
  document.getElementById('side').classList.remove('open'); scrim.classList.remove('show');
  const nodes=[...art.querySelectorAll('.mermaid')].filter(n=>!n.closest('.note'));  // notes draw their own
  nodes.forEach(n=>{ n.textContent = n.textContent; n.id='m'+(mid++); });
  try{ await mermaidJob('loose',()=>mermaid.run({nodes})); }catch(e){ console.warn(e); }
  [...art.querySelectorAll('img'),...nodes].forEach(n=>{ n.tabIndex=0; n.title='クリックで拡大'; });
  if(sec==null) return;
  // Diagrams and images shift the layout, so scroll again after each, unless the reader has moved on
  const stay=()=>run===showRun && !userMoved;
  if(stay()) scrollToSec(sec);
  await Promise.all([...art.querySelectorAll('img')].filter(m=>!m.complete).map(m=>new Promise(r=>{ m.onload=m.onerror=r; })));
  if(stay()) scrollToSec(sec);
}
