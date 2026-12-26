const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const inl=t=>marked.parseInline(t);
let lastDoc=null;
function tocOpenSet(){ try{ return new Set(JSON.parse(localStorage.getItem('tocOpen')||'[]')); }catch(e){ return new Set(); } }
function tocSave(art){ try{ localStorage.setItem('tocOpen', JSON.stringify([...art.querySelectorAll('.toc-doc[open]')].map(d=>d.dataset.id))); }catch(e){} }
function renderToc(art){
  // Global TOC: chapter cards -> filter bar -> files per chapter (collapsible) -> ## rows and ### chips
  const T=DATA.top.toc, open=tocOpenSet();
  let h='<h1>'+esc(document.querySelector('aside h1 a').textContent)+'：全体目次</h1><div class="toc-cards">';
  T.forEach((c,ci)=>{ h+='<a href="#:'+ci+'"><b>'+(ci+1)+'</b><span>'+esc(c.name)+'</span><small>'+esc(c.pages)+' · '+c.docs.length+' ファイル</small></a>'; });
  h+='</div><div class="toc-bar"><input id="tq" type="search" placeholder="目次を絞り込み（例：LoRA、Guardrails、評価）">'
   +'<button type="button" data-act="open">すべて開く</button><button type="button" data-act="close">すべて閉じる</button><span class="hit"></span></div>';
  T.forEach((c,ci)=>{
    h+='<section class="toc-ch" id="s'+ci+'"><h2>'+(ci+1)+'. '+esc(c.name)+'<small>'+esc(c.pages)+'</small></h2>';
    c.docs.forEach((d,di)=>{
      const no=(ci+1)+'.'+(di+1); let h2=0,h3=0,body='',n2=0;
      d.heads.forEach(([lv,text],k)=>{
        if(lv===2){ h2++; h3=0; n2++;
          body+=(body?'</div></li>':'')+'<li><a href="#'+esc(d.id)+':'+k+'"><span class="hn">'+no+'.'+h2+'</span>'+inl(text)+'</a><div class="toc-h3">'; }
        else { h3++; if(!body) body='<li><div class="toc-h3">';
          body+='<a href="#'+esc(d.id)+':'+k+'"><span class="hn">'+no+'.'+h2+'.'+h3+'</span>'+inl(text)+'</a>'; }
      });
      if(body) body+='</div></li>';
      h+='<details class="toc-doc'+(d.id===lastDoc?' last':'')+'" data-id="'+esc(d.id)+'"'+(open.has(d.id)?' open':'')+'>'
        +'<summary><a href="#'+esc(d.id)+'"><span class="hn">'+no+'</span>'+esc(d.title)+'</a><span class="cnt">'+n2+' 項目</span></summary>'
        +'<ol class="toc-h2">'+body+'</ol></details>';
    });
    h+='</section>';
  });
  art.innerHTML=h;
  art.querySelectorAll('.toc-h3:empty').forEach(e=>e.remove());
  art.querySelectorAll('.toc-doc a,.toc-h2 a').forEach(a=>a.folded=fold(a.textContent));
  art.querySelectorAll('.toc-doc').forEach(d=>d.addEventListener('toggle',()=>{ if(!art.querySelector('#tq').value) tocSave(art); }));
  art.querySelectorAll('.toc-bar button').forEach(b=>b.addEventListener('click',()=>{
    art.querySelectorAll('.toc-doc').forEach(d=>{ if(d.style.display!=='none') d.open = b.dataset.act==='open'; });
    if(!art.querySelector('#tq').value) tocSave(art);
  }));
  const q=art.querySelector('#tq'), hit=art.querySelector('.hit');
  onQuery(q,v=>tocFilter(art,parseQuery(v),hit));
}
function tocFilter(art,ts,hit){
  const f=ts.length>0, ok=a=>ts.every(t=>has(a.folded,t));
  const open=tocOpenSet(); let cnt=0;
  unmark(art);
  art.querySelectorAll('.toc-ch').forEach(sec=>{
    let any=false;
    sec.querySelectorAll('.toc-doc').forEach(d=>{
      const tHit = !!f && ok(d.querySelector('summary a'));
      let hHit=false;
      d.querySelectorAll('.toc-h2>li').forEach(li=>{
        const a2=li.querySelector(':scope>a'); const m2 = !f || tHit || (a2 && ok(a2));
        let mc=false;
        li.querySelectorAll('.toc-h3 a').forEach(c=>{ const m=!f || tHit || m2 || ok(c); c.style.display=m?'':'none'; if(f&&ok(c)){mc=true;cnt++;markIn(c,ts);} });
        if(f && a2 && ok(a2)){ cnt++; markIn(a2,ts); }
        li.style.display = (m2||mc)?'':'none'; if(f&&(m2||mc)) hHit=true;
      });
      if(tHit){ cnt++; markIn(d.querySelector('summary a'),ts); }
      const show=!f || tHit || hHit;
      d.style.display=show?'':'none';
      d.open = f ? hHit : open.has(d.dataset.id);
      if(show) any=true;
    });
    sec.style.display=any?'':'none';
  });
  hit.textContent = f ? cnt+' 件' : '';
}
