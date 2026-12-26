let mid=0;
function numberHeadings(art,p){
  // Give every h2/h3 an id (s0, s1, ...); on chapter pages also prefix "chapter.file.h2.h3" numbers
  let h2=0, h3=0;
  const h1=art.querySelector('h1');
  if(p.ch>=0 && h1) h1.insertAdjacentHTML('afterbegin','<span class="hn">'+p.no+'</span>');
  art.querySelectorAll('h2,h3').forEach((h,k)=>{
    h.id='s'+k;
    if(p.ch<0) return;
    let n;
    if(h.tagName==='H2'){ h2++; h3=0; n=p.no+'.'+h2; } else { h3++; n=p.no+'.'+h2+'.'+h3; }
    h.insertAdjacentHTML('afterbegin','<span class="hn">'+n+'</span>');
  });
}
function scrollToSec(sec){
  const el = sec!=null && document.getElementById('s'+sec);
  if(!el){ window.scrollTo(0,0); return; }
  el.scrollIntoView();
  if(!terms.length) return;
  // Coming from a search: if the first hit of this section is below the screen, go to the hit itself
  const next=document.getElementById('s'+(sec+1));
  const hit=[...document.querySelectorAll('#doc mark')].find(m=>el.contains(m) || (el.compareDocumentPosition(m)&4 && !(next && next.compareDocumentPosition(m)&(4|16))));
  if(hit && hit.getBoundingClientRect().bottom>innerHeight-40) hit.scrollIntoView({block:'center'});
}
