// Visible text of marked tokens; for Mermaid only the labels, not the diagram code
function plain(t){
  if(!t) return '';
  if(Array.isArray(t)) return t.map(plain).join('');
  const unesc=x=>x.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&amp;/g,'&');
  switch(t.type){
    case 'code': return (t.lang==='mermaid' ? [...t.text.matchAll(/"([^"]*)"|\|([^|"]+)\|/g)].map(m=>(m[1]||m[2]||'').replace(/<[^>]*>/g,' ')).join(' ') : t.text)+' ';
    case 'table': return [t.header,...t.rows].map(r=>r.map(c=>plain(c.tokens)).join('｜')).join(' ')+' ';
    case 'list': return t.items.map(i=>plain(i.tokens)+' ').join('');
    case 'image': return t.text+' ';
    case 'html': return t.text.replace(/<[^>]*>/g,' ');
    case 'space': case 'br': case 'hr': return ' ';
  }
  const x=t.tokens ? plain(t.tokens) : unesc(t.text||'');
  return ['paragraph','heading','blockquote'].includes(t.type) ? x+' ' : x;
}
let INDEX=null;
function getIndex(){  // built on first use: one entry per h2/h3 section; k is the heading index used in links
  return INDEX ||= PAGES.map((p,i)=>{
    if(p.ch<0) return null;
    const secs=[{k:null,no:'',head:'',up:'',body:''}]; let k=0,h2=0,h3=0,up='';
    marked.lexer(p.md).forEach(t=>{
      if(t.type==='heading' && t.depth===1) return;
      if(t.type==='heading' && t.depth<=3){
        const head=plain(t).trim();
        if(t.depth===2){ h2++; h3=0; up=''; } else h3++;
        secs.push({k:k++,no:p.no+'.'+h2+(h3?'.'+h3:''),head,up,body:''});
        if(t.depth===2) up=head;
      } else secs[secs.length-1].body+=plain(t);
    });
    secs.forEach(s=>{ s.head=fold(s.head); s.up=fold(s.up); s.body=fold(s.body.replace(/\s+/g,' ').trim()); });
    return {i,p,title:fold(p.title),secs};
  }).filter(Boolean);
}
function search(terms){
  const res=[];
  getIndex().forEach(d=>{
    const inTitle=terms.map(t=>has(d.title,t)), seen=[...inTitle];
    let secs=[];
    d.secs.forEach(s=>{
      let score=0, own=0, all=true;
      terms.forEach((t,j)=>{
        const h=has(s.head,t), b=findTerm(s.body,t,5).length;
        if(h||b){ own++; seen[j]=true; score+=(h?8:0)+b; }
        else if(!inTitle[j] && !has(s.up,t)) all=false;
      });
      if(own) secs.push({s,score,all});
    });
    if(!seen.every(Boolean)) return;
    if(secs.some(x=>x.all)) secs=secs.filter(x=>x.all);  // else the terms are spread over several sections
    secs.sort((a,b)=>b.score-a.score);
    const score=inTitle.filter(Boolean).length*30+(secs.length?secs[0].score:0)+Math.min(secs.length,10);
    res.push({d,secs,score});
  });
  return res.sort((a,b)=>b.score-a.score);
}
let terms=[];  // current sidebar query
function buildResults(raw){
  const res=search(terms), info=document.createElement('p');
  info.className='sr-info';
  info.textContent = res.length ? res.length+' ファイル・'+res.reduce((n,r)=>n+r.secs.length,0)+' 項目' : '「'+raw.trim()+'」に一致する項目はありません';
  const row=(d,{s})=>{
    const a=document.createElement('a'); a.className='sec'; a.href='#'+d.p.id+(s.k!=null?':'+s.k:'');
    if(s.no){ const n=document.createElement('span'); n.className='num'; n.textContent=s.no; a.append(n); }
    a.append(markedText(s.head,terms));
    const r=ranges(s.body,terms)[0];
    if(r){
      const from=Math.max(0,r[0]-24), to=Math.min(s.body.text.length,r[1]+60), sm=document.createElement('small');
      sm.append(from?'…':'',markedText(s.body,terms,from,to),to<s.body.text.length?'…':''); a.append(sm);
    }
    return a;
  };
  nav.replaceChildren(info,...res.map(({d,secs})=>{
    const box=document.createElement('div'); box.className='sr';
    const a=document.createElement('a'); a.href='#'+d.p.id; a.dataset.i=d.i;
    const n=document.createElement('span'), t=document.createElement('span');
    n.className='num'; n.textContent=d.p.no; t.append(markedText(d.title,terms)); a.append(n,t);
    box.append(a,...secs.slice(0,3).map(x=>row(d,x)));
    if(secs.length>3){
      const more=document.createElement('details'), sum=document.createElement('summary');
      sum.textContent='他 '+(secs.length-3)+' 項目'; more.append(sum);
      more.addEventListener('toggle',()=>more.append(...secs.slice(3).map(x=>row(d,x))),{once:true});
      box.append(more);
    }
    return box;
  }));
  markActive();
}
function runSearch(raw){
  terms=parseQuery(raw);
  if(terms.length) buildResults(raw); else buildNav();
  if(PAGES[cur].ch>=0){ const art=document.getElementById('doc'); unmark(art); if(terms.length) markIn(art,terms); }
}
function onQuery(input,fn){  // ignore half-typed Japanese (IME) input
  input.addEventListener('input',e=>{ if(!e.isComposing) fn(input.value); });
  input.addEventListener('compositionend',()=>fn(input.value));
}
