const C=ExamCore, DATA=JSON.parse(document.getElementById('data').textContent);
const BANK=C.usable(DATA.questions), byId=Object.fromEntries(BANK.map(q=>[q.id,q]));
const chapterNo=Object.fromEntries(DATA.chapters.map((c,i)=>[c.dir,i]));
const chapterName=d=>d in chapterNo ? (chapterNo[d]+1)+'. '+DATA.chapters[chapterNo[d]].name : 'Chưa phân chương';
const app=document.getElementById('app');

// ---- storage: session = where the reader is and the answers so far, last = {id: 1|0} latest result ----
const KEY='aip-c01-practice:';
const load=(k,d)=>{ try{ return JSON.parse(localStorage.getItem(KEY+k)) ?? d; }catch{ return d; } };
const save=(k,v)=>{ try{ v==null ? localStorage.removeItem(KEY+k) : localStorage.setItem(KEY+k,JSON.stringify(v)); }catch{} };
let s;
const keep=()=>save('session',s);
const wrongBefore=()=>{ const last=load('last',{}); return BANK.filter(q=>last[q.id]===0); };

// ---- small DOM helpers ----
function el(tag,props={},...kids){
  const {data,...rest}=props, n=Object.assign(document.createElement(tag),rest);
  Object.assign(n.dataset,data); n.append(...kids.filter(k=>k!=null&&k!==false)); return n;
}
const btn=(text,onclick,props={})=>el('button',{type:'button',textContent:text,onclick,...props});
const esc=t=>t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
if(window.marked) marked.use({breaks:true,renderer:{html:t=>esc(typeof t==='object'?t.text:t)}});  // HTML in a question is text
function text(md){
  const n=el('div',{className:'q'});
  if(window.marked) n.innerHTML=marked.parse(md); else { n.textContent=md; n.style.whiteSpace='pre-wrap'; }
  return n;
}
// ---- diagrams: Mermaid loads after the page (defer); exam.css sets the colors, so a theme change needs no redraw ----
const mermaidReady=new Promise(done=>addEventListener('DOMContentLoaded',done)).then(()=>mermaid.initialize({
  startOnLoad:false,securityLevel:'strict',suppressErrorRendering:true,theme:'base',
  fontFamily:getComputedStyle(document.body).fontFamily,themeVariables:{fontSize:'15px'},flowchart:{useMaxWidth:false,nodeSpacing:30,rankSpacing:34}}));
mermaidReady.catch(()=>{});  // not loaded: reported where a diagram is missing
const svgs={};  // by code: the screen is redrawn often, the diagram is not
let svgCount=0;
function diagram(code,label){
  const n=el('div',{className:'diagram'}); n.setAttribute('role','img'); n.setAttribute('aria-label',label);
  const put=svg=>{ n.innerHTML=svg; const g=n.firstElementChild; g.style.minWidth=g.getAttribute('width')*.75+'px'; };  // shrinks a little, then scrolls
  if(svgs[code]) put(svgs[code]);
  else mermaidReady.then(()=>mermaid.render('svg'+svgCount++,code)).then(({svg})=>put(svgs[code]=svg))
    .catch(e=>{ console.warn(e); n.removeAttribute('role'); n.textContent='Không vẽ được sơ đồ'; });
  return n;
}
const screen=(...kids)=>app.replaceChildren(...kids.filter(Boolean));

// ---- which questions: '*' = all, '!' = answered wrong last time, otherwise a chapter folder ----
const idsOf=f=>(f==='!' ? wrongBefore() : BANK.filter(q=>f==='*'||q.chapter===f)).map(q=>q.id);
function openSet(filter){
  const ids=idsOf(filter);
  if(filter==='!') ids.forEach(clear);  // to be answered again
  Object.assign(s,{filter,ids,i:0}); keep(); run();
}
function clear(id){ delete s.answers[id]; delete s.checked[id]; }
function begin(){
  if(!BANK.length) return screen(el('h1',{textContent:'Câu hỏi AIP-C01'}),el('p',{textContent:'Chưa có câu hỏi nào có đáp án.'}));
  s=load('session',null) || {filter:'*',ids:[],answers:{},flags:{},checked:{},i:0};
  // The bank may have changed since: pick up new questions, drop removed ones, stay on the same question
  const at=s.ids[s.i];
  s.ids=s.filter==='!' ? s.ids.filter(id=>byId[id]) : idsOf(s.filter);
  if(!s.ids.length){ s.filter='*'; s.ids=idsOf('*'); }
  s.i=Math.max(0,s.ids.indexOf(at)); run();
}
function filterBox(){
  const pick=el('select',{onchange:()=>openSet(pick.value)}), wrong=wrongBefore().length;
  const add=(value,label,n)=>pick.append(el('option',{value,textContent:`${label} (${n} câu)`}));
  add('*','Tất cả',BANK.length);
  if(wrong || s.filter==='!') add('!','Câu sai gần nhất',wrong);
  [...new Set(BANK.map(q=>q.chapter))].sort().forEach(d=>add(d,chapterName(d),BANK.filter(q=>q.chapter===d).length));
  pick.value=s.filter; pick.setAttribute('aria-label','Chọn câu hỏi theo chương'); return pick;
}

// ---- summary: how far the reader is, and every question as a button. Beside the question, or folded above it on a narrow screen ----
const wide=matchMedia('(min-width:1080px)');
let unfolded=false;
wide.onchange=()=>s&&run();
function summary(go){
  const qs=s.ids.map(id=>byId[id]), {answered,right}=C.progress(qs,s);
  const stat=(n,label,small)=>el('div',{className:'stat'},el('b',{textContent:n},small&&el('small',{textContent:small})),el('span',{textContent:label}));
  const grid=el('div',{className:'grid'},...qs.map((q,i)=>{
    const state=C.stateOf(q,s), flagged=s.flags[q.id];
    const b=btn(i+1,()=>{ unfolded=false; go(i); },{className:state+(flagged?' flag':'')+(i===s.i?' now':'')});
    b.setAttribute('aria-label',`Câu ${i+1}${{right:', đúng',wrong:', sai',done:', đã chọn, chưa xem đáp án','':', chưa trả lời'}[state]}${flagged?', đánh dấu':''}`);
    if(i===s.i) b.setAttribute('aria-current','true');
    return b;
  }));
  const box=el('details',{className:'side',open:wide.matches||unfolded,ontoggle:()=>{ if(!wide.matches) unfolded=box.open; if(box.open) reveal(grid); }},
    el('summary',{textContent:`Đã trả lời ${answered}/${qs.length} · Đúng ${right}`}),
    el('div',{className:'in'},
      el('div',{className:'side-head'},el('strong',{textContent:'Danh sách câu'}),btn('✕',()=>showList(true),{id:'list-off',ariaLabel:'Đóng danh sách câu'})),
      el('div',{className:'stats'},stat(answered,'Đã trả lời','/'+qs.length),stat(right,'Đúng',answered>0&&` ${Math.round(right/answered*100)}%`)),
      grid,
      el('div',{className:'legend'},...[['right','Đúng'],['wrong','Sai'],['done','Chưa xem đáp án'],['flag','Đánh dấu']].map(([c,t])=>el('span',{className:c,textContent:t})))));
  return box;
}
// Large screens only: close or open the panel. exam.css does the rest
function showList(off){
  look.listOff=off; save('look',look); drawLook();
  if(!off) reveal(app.querySelector('.grid'));
  document.getElementById(off?'list-on':'list-off').focus({preventScroll:true});
}
// Scroll the grid itself, not the page, until the current question is visible
function reveal(grid,top=grid.scrollTop){
  grid.scrollTop=top;
  const b=grid.querySelector('.now'), y=b.offsetTop-grid.offsetTop;
  if(y<grid.scrollTop || y+b.offsetHeight>grid.scrollTop+grid.clientHeight) grid.scrollTop=y-grid.clientHeight/2;
}

// ---- one question ----
function run(){
  const q=byId[s.ids[s.i]], n=s.ids.length, shown=!!s.checked[q.id], sel=s.answers[q.id]||[];
  const go=i=>{ s.i=i; keep(); run(); scrollTo(0,0); };
  const flag=btn(s.flags[q.id]?'★ Đã đánh dấu':'☆ Đánh dấu',()=>{ s.flags[q.id]=!s.flags[q.id]; keep(); run(); });
  flag.setAttribute('aria-pressed',!!s.flags[q.id]);
  const vi=q.vi && btn(look.vi?'Ẩn tiếng Việt':'Xem tiếng Việt',()=>{ look.vi=!look.vi; save('look',look); run(); document.getElementById('vi').focus({preventScroll:true}); },{id:'vi'});
  const copy=btn('Sao chép',()=>navigator.clipboard.writeText(C.asText(q,look.vi))
    .then(()=>'✓ Đã chép',()=>'✕ Không chép được').then(t=>{ copy.textContent=t; setTimeout(()=>{ copy.textContent='Sao chép'; },1500); }),
    {id:'copy',title:'Sao chép câu hỏi và các phương án'});
  copy.setAttribute('aria-live','polite');
  const full=sel.length===q.select, ok=C.isCorrect(q,sel);
  const redo=shown && btn('Làm lại',()=>{ clear(q.id); keep(); run(); scrollTo(0,0); });
  const check=!shown && btn('Xem đáp án',()=>{
    s.checked[q.id]=1; keep(); const last=load('last',{}); last[q.id]=+C.isCorrect(q,s.answers[q.id]); save('last',last); run();
  },{className:'main',id:'check',disabled:!full});
  const state=shown ? el('span',{className:'state '+(ok?'ok':'bad'),textContent:C.isImageAnswer(q,sel)
      ? `✕ Trùng đáp án theo ảnh (${q.imageAnswer.join(', ')}), khác doc AWS · Đáp án ${q.answer.join(', ')}`
      : (ok?'✓ Đúng':'✕ Sai')+' · Đáp án '+q.answer.join(', ')})
    : el('span',{className:'state hint',textContent:full?'Enter để xem đáp án':q.select>1?`Đã chọn ${sel.length}/${q.select}`:'Bấm vào đáp án hoặc gõ phím A, B, C...'});
  state.setAttribute('role','status');
  const top=app.querySelector('.grid')?.scrollTop, side=summary(go);
  screen(el('div',{className:'cols'},el('div',{className:'main-col'},
    el('div',{className:'head'},el('strong',{textContent:`Câu ${s.i+1}/${n}`}),flag,vi,copy,el('span',{className:'sp'}),filterBox(),btn('☰ Danh sách câu',()=>showList(false),{id:'list-on'})),
    el('div',{className:'card'},text(q.question),translated(q.vi?.question)),
    el('p',{className:'pick',textContent:`Chọn ${q.select} đáp án`}),
    options(q,shown,key=>choose(q,key)),
    shown && analysis(q)),side),
    el('div',{className:'bar'},el('div',{className:'in'},
      btn('← Trước',()=>go(s.i-1),{id:'prev',disabled:s.i===0}),state,redo,check,
      btn('Sau →',()=>go(s.i+1),{id:'next',className:shown?'main':'',disabled:s.i===n-1}))));
  reveal(side.querySelector('.grid'),top);
}
// The Vietnamese text under the original, when the reader has turned it on
function translated(t){
  if(!look.vi||!t) return null;
  const n=text(t); n.classList.add('vi'); return n;
}
function choose(q,key){
  s.answers[q.id]=C.toggle(q,s.answers[q.id],key); keep(); run();
  app.querySelector(`.opt input[value="${CSS.escape(key)}"]`)?.focus({preventScroll:true});  // the screen was redrawn
}
function options(q,shown,pick){
  const sel=s.answers[q.id]||[];
  return el('div',{},...q.options.map(o=>{
    const on=sel.includes(o.key), right=q.answer.includes(o.key), why=shown && q.analysis?.options[o.key];
    const cls=shown ? ' fixed'+(right?' right':' wrong') : on?' sel':'';
    const image=!!q.imageAnswer?.includes(o.key);
    const mark=shown && (right ? '✓ Đáp án đúng' : '✕ Sai')+(on?' · bạn chọn':'');
    const from=shown && q.imageAnswer && [right&&'Theo doc AWS',image&&'Theo ảnh'].filter(Boolean);
    const label=el('label',{},
      el('input',{type:q.select>1?'checkbox':'radio',name:'o-'+q.id,value:o.key,checked:on,
        disabled:shown||(q.select>1&&!on&&sel.length>=q.select),onchange:()=>pick(o.key)}),
      el('span',{className:'k',textContent:o.key}),
      el('div',{className:'body'},mark&&el('div',{className:'mark'},mark,...(from||[]).map(t=>el('span',{className:'from',textContent:t}))),text(o.text),translated(q.vi?.options[o.key])));
    return el('div',{className:'opt'+cls},label,
      // open where it matters most: the right answer and the reader's own choice
      why&&el('details',{className:'why',open:right||image||on},el('summary',{textContent:right?'Vì sao đúng':'Vì sao sai'}),
        q.analysis.diagrams&&diagram(q.analysis.diagrams[o.key],'Sơ đồ đáp án '+o.key),text(why)));
  }));
}
// Needs by options; the first character of a cell is its mark
function compare(q){
  const cls=k=>q.answer.includes(k)?'yes':'', kind={'✓':'ok','✗':'bad','△':'part'};
  const th=(scope,textContent,className='')=>el('th',{scope,textContent,className});
  return el('div',{className:'compare'},el('table',{},
    el('thead',{},el('tr',{},th('col','Yêu cầu'),...q.options.map(o=>th('col',o.key+(cls(o.key)&&(q.imageAnswer?' (doc AWS)':' (đúng)'))+(q.imageAnswer?.includes(o.key)?' (ảnh)':''),cls(o.key))))),
    el('tbody',{},...q.analysis.compare.map(r=>el('tr',{},th('row',r.need),...q.options.map(({key})=>{
      const cell=r.cells[key];
      return el('td',{className:cls(key)},el('b',{className:kind[cell[0]]||'',textContent:cell[0]}),cell.slice(1));
    }))))));
}
// What the check against the AWS documentation found, when it did not confirm the answer
const DOCS_WARN={partial:'Tài liệu AWS chỉ xác nhận một phần đáp án này, xem Lưu ý.',
  not_found:'Chưa tìm thấy tài liệu AWS xác nhận đáp án này.'};
// The two answers side by side, each with its reason and where it comes from
function rivals(q){
  const side=(cls,name,keys,...kids)=>el('div',{className:cls},el('div',{className:'muted',textContent:name}),
    el('strong',{textContent:'Đáp án '+keys.join(', ')}),...kids);
  const {docs,reason}=q.aws_docs, [d]=docs;
  return el('div',{},el('p',{className:'warn',textContent:'⚠ Hai nguồn cho đáp án khác nhau. Trang chấm theo doc AWS.'}),
    el('div',{className:'rivals'},
      side('image','Theo ảnh',q.imageAnswer,text(q.explanation),el('p',{className:'muted',textContent:'Nguồn: ảnh chụp đề, không phải đáp án chính thức của AWS'})),
      side('docs','Theo doc AWS',q.answer,text(reason),el('blockquote',{textContent:d.quote}),
        el('a',{href:d.url,target:'_blank',rel:'noopener',textContent:'Mở trang AWS ↗'}))));
}
function analysis(q){
  const a=q.analysis, tabs=[];
  const add=(name,...kids)=>tabs.push([name,el('div',{className:'card'},...kids)]);
  const title=textContent=>a&&el('h2',{textContent});  // one tab: what the question asks, then the answer
  add(a?'Phân tích đề & tóm tắt':'Tóm tắt',
    title('Phân tích đề'),a&&text(a.scenario),a&&el('p',{},el('strong',{textContent:'Yêu cầu phải đáp ứng'})),
    a&&el('ol',{},...a.requirements.map(t=>el('li',{},...text(t).childNodes))),
    title('Tóm tắt'),q.imageAnswer?rivals(q):el('strong',{textContent:'Đáp án: '+q.answer.join(', ')}),
    a?.compare&&compare(q),!q.imageAnswer&&q.explanation&&text(q.explanation),
    q.answer_source==='claude'&&el('p',{className:'warn',textContent:'⚠ Đáp án do Claude suy luận, chưa được đối chiếu với đáp án chính thức.'}),
    DOCS_WARN[q.aws_docs?.verdict]&&el('p',{className:'warn',textContent:'⚠ '+DOCS_WARN[q.aws_docs.verdict]}),
    q.needs_review&&el('p',{className:'warn',textContent:'⚠ Câu này cần kiểm tra lại với ảnh gốc.'}));
  if(a?.note) add('Lưu ý',text(a.note));
  const docs=q.aws_docs?.docs||[];
  if(docs.length) add(`Doc AWS (${docs.length})`,el('ul',{className:'refs'},...docs.map(d=>el('li',{},
    el('a',{href:d.url,target:'_blank',rel:'noopener',textContent:d.url.replace(/^https:\/\//,'')}),
    el('blockquote',{textContent:d.quote}),el('div',{textContent:d.why})))));
  if(a?.refs.length) add(`Tài liệu (${a.refs.length})`,el('ul',{className:'refs'},...a.refs.map(l=>el('li',{},
    el('a',{href:l.href,target:'_blank',textContent:l.heading||l.page}),
    l.heading&&el('div',{className:'muted',textContent:l.page}),el('div',{textContent:l.why})))));
  else if(q.chapter in chapterNo) add('Tài liệu',el('div',{className:'refs'},el('a',{href:'index.html#:'+chapterNo[q.chapter],target:'_blank',textContent:chapterName(q.chapter)})));
  const buttons=tabs.map(([name],i)=>btn(name,()=>show(i)));
  const show=i=>tabs.forEach(([,panel],k)=>{ panel.hidden=k!==i; buttons[k].setAttribute('aria-selected',k===i); });
  buttons.forEach((b,i)=>{ b.setAttribute('role','tab'); tabs[i][1].setAttribute('role','tabpanel'); tabs[i][1].setAttribute('aria-label',tabs[i][0]); });
  const list=el('div',{className:'tabs'},...buttons); list.setAttribute('role','tablist');
  show(0); return el('div',{},list,...tabs.map(x=>x[1]));
}

// ---- keyboard: A, B, C... choose, Enter = answer / next, left and right = other questions ----
document.addEventListener('keydown',e=>{
  if(!s || e.ctrlKey||e.metaKey||e.altKey || e.target.closest?.('select')) return;
  const press=id=>{ e.preventDefault(); const b=document.getElementById(id); if(b&&!b.disabled) b.click(); };
  if(e.key==='ArrowLeft') return press('prev');
  if(e.key==='ArrowRight') return press('next');
  if(e.key==='Enter' && !e.target.closest?.('button,a,summary')) return press(document.getElementById('check')?'check':'next');
  const q=byId[s.ids[s.i]], o=!s.checked[q.id] && q.options.find(o=>o.key.toLowerCase()===e.key.toLowerCase());
  if(o){ e.preventDefault(); choose(q,o.key); }
});

// ---- text size, light / dark and translation (look.vi), remembered on this device ----
const look=load('look',{size:1}), root=document.documentElement;
const isDark=()=>look.theme ? look.theme==='dark' : matchMedia('(prefers-color-scheme: dark)').matches;
function drawLook(){
  root.style.setProperty('--size',look.size);
  if(look.theme) root.dataset.theme=look.theme;
  root.dataset.list=look.listOff?'off':'on';
  document.getElementById('theme').textContent=isDark()?'☀ Nền sáng':'☾ Nền tối';
}
const resize=d=>{ look.size=Math.min(1.4,Math.max(.8,Math.round((look.size+d)*10)/10)); save('look',look); drawLook(); };
document.getElementById('smaller').onclick=()=>resize(-.1);
document.getElementById('bigger').onclick=()=>resize(.1);
document.getElementById('theme').onclick=()=>{ look.theme=isDark()?'light':'dark'; save('look',look); drawLook(); };
drawLook();
begin();
