function buildNav(){
  nav.innerHTML='';
  const home=document.createElement('a'); home.href='#'; home.className='home'; home.dataset.i=0; home.textContent='全体目次';
  nav.appendChild(home);
  DATA.chapters.forEach((c,ci)=>{
    const items = PAGES.map((p,i)=>[p,i]).filter(([p])=>p.ch===ci);
    const det=document.createElement('details');
    det.dataset.ch=ci;
    det.open = PAGES[cur].ch===ci;
    const sum=document.createElement('summary');
    sum.innerHTML='<span></span><span class="cnt"></span>';
    sum.firstChild.textContent=(ci+1)+'. '+c.name;
    sum.lastChild.textContent=c.docs.length;
    det.appendChild(sum);
    items.forEach(([p,i])=>{
      const a=document.createElement('a');
      a.href='#'+p.id; a.dataset.i=i;
      a.innerHTML='<span class="num"></span><span></span>';
      a.firstChild.textContent = p.no;
      a.lastChild.textContent = p.title;
      det.appendChild(a);
    });
    nav.appendChild(det);
  });
  markActive();
}
function markActive(){
  nav.querySelectorAll('a').forEach(a=>a.classList.toggle('active', +a.dataset.i===cur));
  nav.querySelectorAll('details').forEach(d=>{
    const on = +d.dataset.ch===PAGES[cur].ch;
    d.classList.toggle('cur', on);
    if(on) d.open = true;
  });
  markNotes();
  const act = nav.querySelector('a.active');
  if(act && !terms.length) act.scrollIntoView({block:'nearest'});  // keep the result list where it is
}
