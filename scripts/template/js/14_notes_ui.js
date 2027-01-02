// ---- Notes, UI: buttons and boxes under the headings, marks in the TOCs, the sync dialog ----
const noteStorage=(()=>{ try{ localStorage.getItem('x'); return localStorage; }catch(e){  // storage blocked by the browser
  return {length:0,key:()=>null,getItem:()=>null,removeItem(){},setItem(){ throw e; }}; } })();
const ownNotes=createNotesStore(noteStorage), sharedNotes=createNotesStore(noteStorage,undefined,'aipc01.view.');
let viewing=!!sharedNotes.getMeta('gistId');    // showing the notes of a read-only link instead of our own
let notes=viewing ? sharedNotes : ownNotes;      // the store on the screen
// ==text== is a highlight. Not <mark>: the site search adds and removes those.
const NOTE_HL={extensions:[{name:'noteHl',level:'inline',
  start(src){ const i=src.indexOf('=='); return i<0?undefined:i; },
  tokenizer(src){ const m=/^==(?=[^\s=])([^\n]*?[^\s=])==(?!=)/.exec(src); if(m) return {type:'noteHl', raw:m[0], tokens:this.lexer.inlineTokens(m[1])}; },
  renderer(t){ return '<span class="hl">'+this.parser.parseInline(t.tokens)+'</span>'; }
}]};
const noteMd=new marked.Marked(CJK_STRONG,NOTE_HL,{gfm:true,breaks:true,renderer:NotesCore.noteRenderer});
let noteEdit=null;   // {doc, key} of the box being typed in
let noteBoxes=[];    // boxes on the current page
const notesSync=createNotesSync({store:ownNotes,makeClient:t=>createGistClient(t),
  isEditing:(doc,path)=>!!noteEdit && noteEdit.doc===doc && noteEdit.key===NotesCore.keyOf(path),
  onStatus:()=>drawNoteStatus(), onChange:()=>refreshNotes()});
const notesView=createNotesViewer({store:sharedNotes,client:createGistClient(null),onStatus:()=>drawNoteStatus(),onChange:()=>refreshNotes()});
const notePaths=(()=>{  // doc id -> path of every h2/h3, in page order
  const m=new Map();
  DATA.top.toc.forEach(c=>c.docs.forEach(d=>m.set(d.id,NotesCore.headingPaths(d.heads))));
  return m;
})();

const NOTE_SNIPPETS={
  '表':'| 項目 | 内容 |\n|---|---|\n| A | 説明 |\n| B | 説明 |',
  '図':'```mermaid\nflowchart LR\n  A["開始"] --> B["処理"]\n  B --> C["終了"]\n```'
};
// Pasted HTML (Excel, Word, Google Sheets, web pages) -> note text, or null when it holds no real table
function pastedTables(html){
  const body=new DOMParser().parseFromString(html,'text/html').body;  // inert: runs and loads nothing
  body.querySelectorAll('style,script,title').forEach(e=>e.remove());
  const squeeze=t=>t.replace(/[\s\u00a0]+/g,' ');
  const cell=n=>[...n.childNodes].map(c=>{
    if(c.nodeType===3) return squeeze(c.data);
    if(c.nodeType!==1) return '';
    if(c.tagName==='BR') return '\n';
    const t=cell(c);
    if(/^(B|STRONG)$/.test(c.tagName) && t.trim() && !/[\n*]/.test(t)) return t.replace(/^(\s*)(.*?)(\s*)$/,'$1**$2**$3');
    return /^(P|DIV|LI|TR)$/.test(c.tagName) ? '\n'+t+'\n' : t;
  }).join('');
  let found=false;
  const table=el=>{
    const grid=[];
    [...el.rows].forEach((tr,y)=>{
      const row=grid[y]||=[]; let x=0;
      [...tr.cells].forEach(td=>{
        while(row[x]!==undefined) x++;
        const w=Math.min(td.colSpan,50), h=Math.min(td.rowSpan||1,el.rows.length-y);
        for(let j=0;j<h;j++) for(let i=0;i<w;i++) (grid[y+j]||=[])[x+i]='';  // merged cells: text in the first one only
        row[x]=cell(td); x+=w;
      });
    });
    const rows=grid.map(r=>Array.from(r,c=>c||''));
    if(rows.flat().filter(c=>c.trim()).length>1) found=true;
    return NotesCore.tableText(rows);
  };
  const walk=n=>[...n.childNodes].map(c=>{
    if(c.nodeType===3) return squeeze(c.data);
    if(c.nodeType!==1) return '';
    if(c.tagName==='TABLE') return '\n\n'+table(c)+'\n\n';
    if(c.tagName==='BR') return '\n';
    if(c.tagName==='LI') return '\n- '+walk(c).trim();
    return /^(P|DIV|H[1-6]|UL|OL|SECTION|ARTICLE|BLOCKQUOTE|PRE)$/.test(c.tagName) ? '\n\n'+walk(c)+'\n\n' : walk(c);
  }).join('');
  const text=walk(body).replace(/[ \t]*\n[ \t]*/g,'\n').replace(/\n{3,}/g,'\n\n').trim();
  return found ? text : null;
}
const NOTE_TAGS={important:'重要',review:'要復習',done:'理解済み'};
const make=(tag,cls,text,props={})=>Object.assign(document.createElement(tag),{className:cls||'',textContent:text||''},tag==='button'?{type:'button'}:{},props);
let noteDiagram=0; const noteSvgs=new Map();  // code -> svg, so that typing elsewhere in a note does not redraw its diagrams
function drawNote(view,body){
  view.innerHTML=noteMd.parse(body); wrapHeaders(view);
  view.querySelectorAll('.mermaid').forEach(async el=>{
    const code=el.textContent, put=svg=>{ el.innerHTML=svg; el.tabIndex=0; el.title='クリックで拡大'; };
    if(noteSvgs.has(code)){ put(noteSvgs.get(code)); return; }
    const id='nm'+(noteDiagram++);
    try{
      const {svg}=await mermaidJob('strict',()=>mermaid.render(id,NotesCore.safeDiagram(code)));
      if(noteSvgs.size>50) noteSvgs.clear();
      noteSvgs.set(code,svg); put(svg);
    }catch(e){
      document.getElementById('d'+id)?.remove();  // mermaid leaves its error drawing behind
      el.replaceWith(make('p','note-err','図の書き方に誤りがあります。'),make('pre','',code));
    }
  });
}
const noteFold={  // folded or not, remembered on this device; undefined = decide by length
  all(){ try{ return JSON.parse(notes.getMeta('fold'))||{}; }catch(e){ return {}; } },
  set(id,v){ try{ notes.setMeta('fold',JSON.stringify({...this.all(),[id]:v})); }catch(e){} }
};
function noteBox(doc,path){
  const {keyOf,splitTag,joinTag}=NotesCore, key=keyOf(path), id=doc+'#'+key;
  const el=make('div','note','',{tabIndex:-1}), btn=make('button','note-btn','📝');
  const box={doc,key,el,btn,draw,open}, editing=()=>!!noteEdit && noteEdit.box===box;
  const tagSelect=(tag,onPick)=>{
    const sel=make('select','note-tag','',{title:'分類'}); sel.setAttribute('aria-label','分類');
    sel.append(new Option('分類なし',''),...Object.entries(NOTE_TAGS).map(([v,t])=>new Option(t,v)));
    sel.value=tag; sel.addEventListener('change',()=>{ el.dataset.tag=sel.value; onPick(sel.value); });
    return sel;
  };
  function store(text){ notes.setText(doc,path,text); notesSync.schedule(); markNotes(); drawNoteState(); }

  function draw(){
    if(editing()) return;
    const raw=notes.get(doc,path), {tag,body}=splitTag(raw), label=raw?'ノートを編集':'ノートを追加';
    btn.hidden=viewing; btn.classList.toggle('has',!!raw); btn.title=label; btn.setAttribute('aria-label',label);
    el.hidden=!raw; el.dataset.tag=tag; el.classList.remove('edit'); el.replaceChildren();
    if(!raw) return;
    const head=make('div','note-head'), fold=make('button','note-fold'), sum=make('span','note-sum'), view=make('div','note-view','',{tabIndex:0,title:'クリックで編集'});
    if(viewing){ view.title=''; view.classList.add('ro'); }
    const edit=make('button','','編集'), del=make('button','','削除');
    const setFold=on=>{ el.classList.toggle('folded',on); fold.textContent=(on?'▸':'▾')+' ノート'; fold.setAttribute('aria-expanded',!on); };
    sum.textContent=(body.split('\n').find(l=>/[^\s|`:#=*-]/.test(l) && !l.startsWith('```'))||'').replace(/\*\*|==|^[\s#>|-]+/g,'').slice(0,80);
    setFold(noteFold.all()[id] ?? (body.length>600 || body.split('\n').length>15));
    const toggle=()=>{ const on=!el.classList.contains('folded'); setFold(on); noteFold.set(id,on); };
    fold.addEventListener('click',toggle); sum.addEventListener('click',toggle);
    edit.addEventListener('click',open);
    del.addEventListener('click',()=>{
      try{ store(''); }catch(e){ noteToast('この端末に保存できません。'); return; }
      refreshNotes();
      noteToast('ノートを削除しました',()=>{ const now=notes.get(doc,path); store(now ? now+'\n\n'+body : raw); refreshNotes(); });
    });
    const sel=tagSelect(tag,t=>{ try{ store(joinTag(t,splitTag(notes.get(doc,path)).body)); }catch(e){ noteToast('この端末に保存できません。'); draw(); } });
    head.append(fold,sum,make('span','note-state'),...(viewing ? [make('span','note-label',NOTE_TAGS[tag])] : [sel,edit,del]));
    drawNote(view,body);
    if(viewing){ el.append(head,view); drawNoteState(); return; }
    view.addEventListener('click',e=>{ if(!e.target.closest('a,.mermaid') && !String(getSelection())) open(); });
    view.addEventListener('keydown',e=>{ if(e.key==='Enter' && e.target===view){ e.preventDefault(); open(); } });
    el.append(head,view); drawNoteState();
  }

  function open(){
    if(viewing) return;
    if(editing()){ el.querySelector('textarea').focus(); return; }
    let {tag,body}=splitTag(notes.get(doc,path)), timer=0;
    const ta=make('textarea','','',{value:body,placeholder:'ノートを書く（自動保存）。表は Excel などから貼り付けできます'}), view=make('div','note-view note-prev');
    const err=make('p','note-err','この端末に保存できません。内容をコピーして控えてください。',{hidden:true}), bar=make('div','note-head note-bar');
    ta.setAttribute('aria-label','ノート'); view.setAttribute('aria-label','プレビュー');
    const fit=()=>{ ta.style.height='auto'; ta.style.height=ta.scrollHeight+2+'px'; };
    const preview=()=>{ if(!editing()) return; view.hidden=!ta.value.trim(); drawNote(view,ta.value); };
    const save=()=>{ try{ store(joinTag(tag,ta.value)); err.hidden=true; }catch(e){ err.hidden=false; } return err.hidden; };
    const insert=(text,from,to)=>{  // execCommand keeps Ctrl+Z working and fires "input"
      ta.focus(); ta.setSelectionRange(from,to);
      if(!document.execCommand('insertText',false,text)){ ta.setRangeText(text,from,to,'end'); ta.dispatchEvent(new Event('input')); }
    };
    const insertBlock=text=>{  // on its own lines at the cursor
      const a=ta.selectionStart, b=ta.selectionEnd, before=ta.value.slice(0,a);
      const pre=!before||before.endsWith('\n\n') ? '' : before.endsWith('\n') ? '\n' : '\n\n';
      insert(pre+text+(ta.value.slice(b).startsWith('\n') ? '\n' : '\n\n'),a,b);
    };
    const wrap=m=>{  // put m around the selection, or take it away
      const v=ta.value, a=ta.selectionStart, b=ta.selectionEnd, n=m.length;
      if(b>a && v.slice(a-n,a)===m && v.slice(b,b+n)===m){ insert(v.slice(a,b),a-n,b+n); ta.setSelectionRange(a-n,b-n); return; }
      insert(m+v.slice(a,b)+m,a,b); ta.setSelectionRange(a+n,b+n);
    };
    const list=()=>{
      const v=ta.value, a=v.lastIndexOf('\n',ta.selectionStart-1)+1, e=v.indexOf('\n',ta.selectionEnd), b=e<0?v.length:e;
      const lines=v.slice(a,b).split('\n'), on=lines.every(l=>l.startsWith('- ')), t=lines.map(l=>on?l.slice(2):'- '+l).join('\n');
      if(t) insert(t,a,b); else { ta.setSelectionRange(a,b); document.execCommand('delete'); }
    };
    const tool=(text,title,fn)=>{ const b=make('button','',text,{title}); b.setAttribute('aria-label',title); b.addEventListener('click',fn); return b; };
    bar.addEventListener('mousedown',e=>{ if(e.target.closest('button')) e.preventDefault(); });  // keep the cursor in the text
    bar.append(tool('B','太字（Ctrl+B）',()=>wrap('**')),tool('ab','マーカー',()=>wrap('==')),tool('リスト','箇条書き',list),
      ...Object.entries(NOTE_SNIPPETS).map(([n,t])=>tool('＋ '+n,n+'のひな形を挿入',()=>{ ta.selectionStart=ta.selectionEnd; insertBlock(t); })),
      make('span','note-state'),tagSelect(tag,t=>{ tag=t; save(); }),tool('完了','編集を終える（Esc）',close));
    bar.children[0].style.fontWeight='700'; bar.children[1].className='hl';
    ta.addEventListener('input',()=>{ fit(); save(); clearTimeout(timer); timer=setTimeout(preview,200); });
    ta.addEventListener('paste',e=>{
      const d=e.clipboardData, html=d.getData('text/html'), rows=NotesCore.tsvRows(d.getData('text/plain'));
      const text=(html && pastedTables(html)) || (rows && NotesCore.tableText(rows));
      if(text){ e.preventDefault(); insertBlock(text); }  // anything else: normal paste
    });
    ta.addEventListener('keydown',e=>{ if((e.ctrlKey||e.metaKey) && !e.altKey && e.key.toLowerCase()==='b'){ e.preventDefault(); wrap('**'); } });
    const body2=make('div','note-body'); body2.append(ta,view);
    el.hidden=false; el.classList.add('edit'); el.classList.remove('folded'); el.replaceChildren(bar,body2,err);
    noteEdit={doc,key,box,save,failed:()=>!err.hidden}; fit(); preview(); drawNoteState(); ta.focus();
  }
  function close(){
    if(!editing() || (noteEdit.failed() && !noteEdit.save())) return;  // keep unsaved text on the screen
    noteEdit=null; noteFold.set(id,false); draw(); notesSync.schedule(300);  // merges what was held back while typing
  }
  el.addEventListener('focusout',e=>{  // leaving the box ends editing; moving inside it, the zoom viewer or another window does not
    if(editing() && !el.contains(e.relatedTarget) && !zoom.open && document.hasFocus()) close();
  });
  el.addEventListener('keydown',e=>{ if(e.key==='Escape' && editing()){ e.stopPropagation(); close(); btn.focus({preventScroll:true}); } });
  btn.addEventListener('mousedown',e=>{ if(editing()) e.preventDefault(); });
  btn.addEventListener('click',()=>{ if(editing()) close(); else open(); });
  noteBoxes.push(box); draw();
  return box;
}
let noteToastTimer=0;
function noteToast(text,undo){
  document.getElementById('ntoast')?.remove(); clearTimeout(noteToastTimer);
  const t=make('div','',text,{id:'ntoast'}); t.setAttribute('role','status');
  if(undo){ const b=make('button','','元に戻す'); b.addEventListener('click',()=>{ t.remove(); undo(); }); t.append(b); }
  document.body.append(t); noteToastTimer=setTimeout(()=>t.remove(),8000);
}
function drawNoteState(){  // small text in every box: is it saved, is it synced
  const s=notesSync.status.state, text=viewing ? '閲覧専用' : !notes.getMeta('token') ? '保存済み' : {ok:'同期済み',syncing:'同期中…',error:'保存済み・同期エラー'}[s]||'保存済み・同期待ち';
  document.querySelectorAll('.note-state').forEach(e=>{ e.textContent = noteEdit && noteEdit.box.el.contains(e) && noteEdit.failed() ? '' : text; });
}

// Called by show() after the page has been drawn
function attachNotes(art,p){
  noteBoxes=[];
  if(noteEdit){ noteEdit=null; notesSync.schedule(300); }  // the box went away with the old page
  if(p.ch<0) return;
  const paths=notePaths.get(p.id), put=(h,path)=>{ const b=noteBox(p.id,path); h.append(b.btn); h.after(b.el); };
  const h1=art.querySelector('h1'); if(h1) put(h1,[]);
  heads.forEach((h,k)=>{ if(paths[k]) put(h,paths[k]); });
  const lost=document.createElement('section'); lost.id='nlost'; art.append(lost);
  drawLostNotes();
  drawNoteState();  // the boxes were filled before they were on the page
}
// Notes whose heading was renamed or removed: shown at the end of their page
function drawLostNotes(){
  const el=document.getElementById('nlost'), p=PAGES[cur]; if(!el || p.ch<0) return;
  const known=new Set([[],...notePaths.get(p.id)].map(NotesCore.keyOf));
  noteBoxes=noteBoxes.filter(b=>known.has(b.key)); el.replaceChildren();
  const lost=notes.read(p.id).filter(n=>n.text && !known.has(NotesCore.keyOf(n.path)));
  if(!lost.length) return;
  const t=document.createElement('p'); t.className='note-lost'; t.textContent='元の見出しが見つからないノート'; el.append(t);
  lost.forEach(n=>{
    const h=document.createElement('p'), b=noteBox(p.id,n.path);
    h.className='note-src'; h.textContent=n.path.filter(Boolean).join(' › '); h.append(b.btn); el.append(h,b.el);
  });
}

// Marks in the sidebar, the on-page TOC and the global TOC (drawn by CSS from data-note).
// A page shows its most urgent category.
function markNotes(){
  const rank=['done','none','review','important'], pages=new Map(), secs=new Map();
  notes.docs().forEach(doc=>{
    const keys=(notePaths.get(doc)||[]).map(NotesCore.keyOf);
    notes.read(doc).filter(n=>n.text).forEach(n=>{
      const t=NotesCore.splitTag(n.text).tag||'none', k=keys.indexOf(NotesCore.keyOf(n.path));
      if(rank.indexOf(t)>rank.indexOf(pages.get(doc))) pages.set(doc,t);
      if(k>=0) secs.set(doc+':'+k,t);
    });
  });
  const mark=(sel,map)=>document.querySelectorAll(sel).forEach(a=>{
    const t=map.get(decodeURIComponent(a.hash.slice(1))); if(t) a.dataset.note=t; else delete a.dataset.note;
  });
  mark('#nav a[data-i], .toc-doc>summary a',pages); mark('#otl a, .toc-h2 a',secs);
}
function refreshNotes(){
  noteBoxes.forEach(b=>b.draw());
  if(!noteEdit || !noteEdit.box.el.closest('#nlost')) drawLostNotes();
  markNotes();
}

// ---- Sync dialog, opened from the sidebar ----
const nsync=document.getElementById('nsync'), nsdlg=document.getElementById('nsdlg');
nsync.addEventListener('click',()=>nsdlg.showModal());
nsdlg.querySelector('.close').addEventListener('click',()=>nsdlg.close());
nsdlg.querySelector('.off').addEventListener('click',()=>notesSync.disconnect());
nsdlg.querySelector('form').addEventListener('submit',async e=>{
  e.preventDefault();
  const input=nsdlg.querySelector('input'), go=nsdlg.querySelector('[type=submit]'), err=nsdlg.querySelector('.note-err');
  const token=input.value.trim()||ownNotes.getMeta('token'); if(!token) return;
  go.disabled=true; err.hidden=true;
  try{ await notesSync.connect(token); input.value=''; if(viewing) leaveView(); }
  catch(x){ err.textContent=noteErrText(x.kind); err.hidden=false; }
  go.disabled=false;
});
const noteErrText=k=>({
  auth:'トークンが無効か期限切れです。新しいトークンを入力してください。', scope:'トークンに gist の権限がありません。',
  missing:'Gist が見つかりません。もう一度「接続」を押すと作り直します（この端末のノートは残っています）。',
  network:'GitHub に接続できません。', rate:'GitHub の利用回数の上限に達しました。しばらくしてから再試行します。',
  local:'この端末に保存できません。ブラウザーの空き容量や設定を確認してください。'}[k]||'GitHub でエラーが発生しました。');
function noteStatusText(s){
  if(s.state==='off') return '未接続';
  if(s.state==='syncing') return '同期中…';
  if(s.state==='ok') return '同期済み（'+new Date(notes.getMeta('lastSync')).toLocaleString('ja-JP',{dateStyle:'short',timeStyle:'short'})+'）';
  if(s.state==='pending') return '同期待ち'+(s.kind?'：'+noteErrText(s.kind):'');
  if(s.kind==='broken') return 'エラー：読めないファイルがあるため上書きしていません'+(s.bad.length?'（'+s.bad.join('、')+'）':'');
  return 'エラー：'+noteErrText(s.kind);
}
function drawNoteStatus(){
  drawNoteState();
  const s=viewing ? notesView.status : notesSync.status, token=ownNotes.getMeta('token');
  nsync.querySelector('.st').textContent=s.state==='error'?'エラー ⚠':viewing?'共有ノートを閲覧中':noteStatusText({state:s.state});
  nsync.classList.toggle('err',s.state==='error');
  nsdlg.querySelector('.st').textContent='状態：'+(viewing ? '共有ノートを閲覧中・'+(s.kind==='missing' ? '共有ノートが見つかりません。リンクが正しいか、共有が終了していないか確認してください。' : noteStatusText(s)) : noteStatusText(s)); nsdlg.classList.toggle('err',s.state==='error');
  nsdlg.querySelector('.off').hidden=viewing || !token;
  nsdlg.querySelector('.share').hidden=viewing || !token || !ownNotes.getMeta('gistId');
  nsdlg.querySelector('.viewing').hidden=!viewing;
}

// ---- Read-only link: site address + #view=<gist id>. It never holds the token ----
function setViewing(on){
  viewing=on; notes=on ? sharedNotes : ownNotes; noteEdit=null;  // typed text is already saved
  refreshNotes(); drawNoteStatus();
}
function leaveView(){ notesView.close(); setViewing(false); }
function takeViewLink(){  // true when the address was such a link
  const id=NotesCore.viewId(location.hash); if(!id) return false;
  history.replaceState(null,'',location.href.split('#')[0]);
  if(ownNotes.getMeta('token') && ownNotes.getMeta('gistId')===id){  // our own notes: keep them editable
    if(viewing) leaveView();
    noteToast('この端末で同期中のノートです'); return true;
  }
  try{ notesView.open(id); }catch(e){ noteToast('この端末に保存できないため、共有ノートを表示できません。'); return true; }
  setViewing(true); noteToast('共有ノートを表示しています（閲覧専用）');
  return true;
}
nsdlg.querySelector('.leave').addEventListener('click',leaveView);
nsdlg.querySelector('.copy').addEventListener('click',async e=>{
  const b=e.currentTarget, link=location.href.split('#')[0]+'#view='+ownNotes.getMeta('gistId');
  try{ await navigator.clipboard.writeText(link); b.textContent='✓ コピーしました'; setTimeout(()=>{ b.textContent='閲覧用リンクをコピー'; },1500); }
  catch(x){ prompt('このリンクをコピーしてください',link); }
});

// ---- When to sync, and changes made in another tab ----
document.addEventListener('visibilitychange',()=>{ notesSync.run(); if(viewing && !document.hidden) notesView.refresh(); });  // also when leaving: do not wait for the timer
window.addEventListener('online',()=>{ notesSync.run(); if(viewing) notesView.run(); });
window.addEventListener('storage',e=>{
  const shared=!!sharedNotes.getMeta('gistId');
  if(shared!==viewing){ setViewing(shared); if(shared) notesView.run(); }  // a link was opened or closed in another tab
  else if(e.key===null || e.key.startsWith(notes.DOC)) refreshNotes();
  else if(e.key===ownNotes.PRE+'token') notesSync.run();
});
