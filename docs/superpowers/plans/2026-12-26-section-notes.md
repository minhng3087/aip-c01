# Per-section Notes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let the reader keep Markdown notes on every page, `##` and `###` of the static study site, synced between devices through a secret GitHub Gist.

**Architecture:** Notes live in `localStorage` first and are merged three-way with a gist, one gist file per page. Logic without DOM (core, store, gist client, sync) is in separate files tested with Node; one UI file hooks into the existing page rendering. `build_index.py` already joins every `template/js/*.js` and `template/css/*.css` in name order, so it needs no change.

**Tech Stack:** Plain JavaScript (no bundler), marked 12.0.2, mermaid 11.17.2, Python 3.12 build script, `node --test`.

**Spec:** `docs/superpowers/specs/2026-12-26-section-notes-design.md`

## Global Constraints

- No new runtime or test dependency; the site stays static on GitHub Pages; `package_zip.py`, `build_index.py` and `pages.yml` do not change.
- UI labels are Japanese; code comments are English, like the rest of the repo.
- All JS files share one `<script>` scope: no `import`/`export`, no duplicate top-level names, never write `</script>`, `__DATA__`, `__TITLE__`, `__CSS__` or `__JS__` in them.
- The token goes only into the `Authorization` header of requests to `https://api.github.com`; never into a URL, log or error message.
- Notes on the device are never lost because of a sync error.
- Work on branch `feature/section-notes`. Do not push.

## Files

| File | Responsibility |
|---|---|
| `scripts/template/js/10_notes_core.js` | Identity, merge, gist file format, safe Markdown renderer |
| `scripts/template/js/11_notes_store.js` | Notes in `localStorage` |
| `scripts/template/js/12_notes_gist.js` | GitHub Gist API client and error kinds |
| `scripts/template/js/13_notes_sync.js` | Pull, merge, push, status |
| `scripts/template/js/14_notes_ui.js` | Buttons, boxes, marks, sync dialog, sync triggers |
| `scripts/template/js/20_main.js` | Was `10_main.js`; must be loaded last |
| `scripts/template/css/06_notes.css` | Styles (sorts before `06_print.css`) |
| `tests/notes.test.js` | Node tests for files 10–13 |

---

### Task 1: Core

**Files:**
- Create: `scripts/template/js/10_notes_core.js`
- Test: `tests/notes.test.js`
- Rename: `scripts/template/js/10_main.js` → `scripts/template/js/20_main.js`

**Interfaces:**
- Consumes: nothing
- Produces: `NotesCore` = `{META_FILE, SEP, keyOf(path) → string, headingPaths([[level,text]]) → string[][], splitTag(text) → {tag,body}, joinTag(tag,body) → string, merge(base,local,remote) → string, fileName(doc) → string, encodeFile(doc,notes) → string, decodeFile(name,content) → {v,doc,notes} (throws), tableText(rows) → string, tsvRows(text) → string[][]|null, safeDiagram(code) → string, noteRenderer}`

- [ ] **Step 0: Free the file names 10–14.** The JS files are joined in name order and `10_main.js` starts the site, so it must stay last.

```bash
git mv scripts/template/js/10_main.js scripts/template/js/20_main.js
```

- [ ] **Step 1: Write the failing tests.** Create `tests/notes.test.js`:

````js
// Run: node --test tests/notes.test.js
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const JS=path.join(__dirname,'..','scripts','template','js');
// The site files share one <script> scope, so load them the same way
const src=['10_notes_core.js','11_notes_store.js','12_notes_gist.js','13_notes_sync.js'].filter(f=>fs.existsSync(path.join(JS,f)))
  .map(f=>fs.readFileSync(path.join(JS,f),'utf8')).join('\n');
const pick=n=>`${n}:typeof ${n}==='undefined'?undefined:${n}`;
const {NotesCore:C,createNotesStore,GistError,createGistClient,createNotesSync}=
  new Function(src+`;return {${['NotesCore','createNotesStore','GistError','createGistClient','createNotesSync'].map(pick)}}`)();

// ---- core ----
test('headingPaths: h2, h3, duplicates, h3 before the first h2',()=>{
  assert.deepEqual(C.headingPaths([[3,'x'],[2,'A'],[3,'x'],[3,'x'],[2,'A'],[3,'x']]),
    [['','x'],['A'],['A','x'],['A','x ~2'],['A ~2'],['A ~2','x']]);
});
test('headingPaths: inserting a section keeps the other paths',()=>{
  const before=C.headingPaths([[2,'A'],[3,'x'],[2,'B']]), after=C.headingPaths([[2,'New'],[2,'A'],[3,'n'],[3,'x'],[2,'B']]);
  before.forEach(p=>assert.ok(after.some(q=>C.keyOf(q)===C.keyOf(p))));
});
test('headingPaths: a renamed heading no longer matches',()=>{
  assert.notDeepEqual(C.headingPaths([[2,'A']]),C.headingPaths([[2,'A2']]));
});
test('merge: every row of the table',()=>{
  assert.equal(C.merge('b','x','x'),'x');
  assert.equal(C.merge('b','b','r'),'r');
  assert.equal(C.merge('b','l','b'),'l');
  assert.equal(C.merge('b','','b'),'');
  assert.equal(C.merge('b','b',''),'');
  assert.equal(C.merge('b','','r'),'r');
  assert.equal(C.merge('b','l',''),'l');
  assert.equal(C.merge('b','l','r'),'r\n\n'+C.SEP+'\n\nl');
});
test('tags: split, join, and merge apart from the text',()=>{
  const t=(tag,b)=>C.joinTag(tag,b);
  assert.deepEqual(C.splitTag(t('review','x\ny')),{tag:'review',body:'x\ny'}); assert.deepEqual(C.splitTag('<!--tag:evil-->x'),{tag:'',body:'<!--tag:evil-->x'});
  assert.equal(t('done','  '),''); assert.equal(t('','x'),'x');
  assert.equal(C.merge('x',t('done','x'),'y'),t('done','y'));           // tag here, text there
  assert.equal(C.merge(t('done','x'),t('done','y'),'x'),'y');           // tag removed there
  assert.equal(C.merge('x',t('done','x'),t('review','x')),t('done','x'));  // both changed: this device
  assert.equal(C.merge('x','',t('done','x')),'');                       // only the tag changed: the deletion stays
});
test('file format: round trip, empty notes dropped, foreign files rejected',()=>{
  const doc='03_a/05_b.md', name=C.fileName(doc);
  assert.equal(name,'03_a__05_b.json');
  const s=C.encodeFile(doc,[{path:['A'],text:'t',base:'z',updatedAt:'1'},{path:[],text:'',updatedAt:'1'}]);
  assert.deepEqual(C.decodeFile(name,s),{v:1,doc,notes:[{path:['A'],text:'t',updatedAt:'1'}]});
  for(const bad of ['{','null','{"v":2,"doc":"03_a/05_b.md","notes":[]}','{"v":1,"doc":"other.md","notes":[]}','{"v":1,"doc":"03_a/05_b.md","notes":[{"path":"A","text":"t"}]}'])
    assert.throws(()=>C.decodeFile(name,bad));
});
test('noteRenderer: raw HTML, unsafe links and images are neutralised',()=>{
  const r=C.noteRenderer;
  assert.equal(r.html('<img src=x onerror=alert(1)>'),'&lt;img src=x onerror=alert(1)&gt;');
  for(const u of ['javascript:alert(1)',' javascript:alert(1)','data:text/html,x','//evil.example',null]) assert.equal(r.link(u,null,'t'),'t');
  assert.match(r.link('https://a.example/"x',null,'t'),/^<a href="https:\/\/a\.example\/&quot;x" target="_blank" rel="noopener noreferrer">t<\/a>$/);
  assert.equal(r.link('#a:1',null,'t'),'<a href="#a:1">t</a>');
  assert.equal(r.image('https://a.example/x.png',null,'<b>'),'&lt;b&gt;');
  assert.doesNotMatch(r.heading('t'),/<h\d/);
  assert.equal(r.code('A-->B<b>','mermaid'),'<div class="mermaid">A--&gt;B&lt;b&gt;</div>');
  assert.equal(r.code('x','js'),false);
});

test('tableText and tsvRows: pasted cells become a Markdown table',()=>{
  assert.equal(C.tableText([['A','B',''],['x|y','1\n2',''],['','','']]),'| A | B |\n| --- | --- |\n| x\\|y | 1<br>2 |');
  assert.equal(C.tableText([['','']]),'');
  assert.deepEqual(C.tsvRows('A\tB\r\n1\t2\r\n'),[['A','B'],['1','2']]);
  for(const t of ['one\ttwo','a\nb','a\tb\nc','\tx\n\ty']) assert.equal(C.tsvRows(t),null);
  assert.equal(C.noteRenderer.html('<br>'),'<br>'); assert.equal(C.noteRenderer.html('<br onclick=x>'),'&lt;br onclick=x&gt;');
});
test('safeDiagram: tags become text, diagram syntax stays',()=>{
  assert.equal(C.safeDiagram('A["<img src=x>a<br/>b</b>"]'),'A["#lt;img src=x>a<br/>b#lt;/b>"]');
  assert.equal(C.safeDiagram('<<<img src=x>'),'<<#lt;img src=x>');
  for(const s of ['A <--> B','Animal <|-- Duck','class A{\n <<interface>>\n}']) assert.equal(C.safeDiagram(s),s);
});
````

- [ ] **Step 2: Run them and see the new ones fail**

Run: `node --test tests/notes.test.js`
Expected: FAIL (the new names are `undefined`); tests from earlier tasks still pass.

- [ ] **Step 3: Write `scripts/template/js/10_notes_core.js`**

````js
// ---- Notes, pure part: identity of a note, merging, gist file format, safe Markdown. No DOM, no storage. ----
const NotesCore=(()=>{
  const META_FILE='aip-c01-notes.json', SEP='--- 競合：この端末の内容 ---';
  const keyOf=path=>JSON.stringify(path);
  // heads = [[level, raw heading text], ...] as in DATA.top.toc. A repeated path gets " ~2", " ~3", ... on its last part.
  function headingPaths(heads){
    const seen=new Map(); let h2='';
    const uniq=path=>{
      const k=keyOf(path), n=(seen.get(k)||0)+1; seen.set(k,n);
      return n===1 ? path : [...path.slice(0,-1), path[path.length-1]+' ~'+n];
    };
    return heads.map(([lv,text])=>{
      if(lv!==2) return uniq([h2,text]);
      const p=uniq([text]); h2=p[0]; return p;
    });
  }
  // The category of a note is a comment on its first line, so it is stored and synced with the text
  function splitTag(text){
    const m=/^<!--tag:(important|review|done)-->\n?/.exec(text);
    return m ? {tag:m[1],body:text.slice(m[0].length)} : {tag:'',body:text};
  }
  const joinTag=(tag,body)=>!body.trim() ? '' : tag ? '<!--tag:'+tag+'-->\n'+body : body;
  // Three-way merge. "" means "no note".
  function mergeBody(base,local,remote){
    if(local===remote || remote===base) return local;
    if(local===base) return remote;
    if(!local || !remote) return local||remote;  // an edit wins over a deletion
    return remote+'\n\n'+SEP+'\n\n'+local;
  }
  function merge(base,local,remote){
    const [b,l,r]=[base,local,remote].map(splitTag);
    return joinTag(l.tag===b.tag ? r.tag : l.tag, mergeBody(b.body,l.body,r.body));
  }
  const fileName=doc=>doc.replace(/\//g,'__').replace(/\.md$/,'')+'.json';
  function encodeFile(doc,notes){
    const list=notes.filter(n=>n.text).map(({path,text,updatedAt})=>({path,text,updatedAt}))
      .sort((a,b)=>keyOf(a.path)<keyOf(b.path)?-1:1);
    return JSON.stringify({v:1,doc,notes:list},null,1);
  }
  function decodeFile(name,content){  // throws when the file is not one of ours, so that it is never overwritten
    const d=JSON.parse(content);
    const ok=d && d.v===1 && typeof d.doc==='string' && fileName(d.doc)===name && Array.isArray(d.notes)
      && d.notes.every(n=>n && Array.isArray(n.path) && n.path.every(s=>typeof s==='string') && typeof n.text==='string');
    if(!ok) throw new Error('unexpected format');
    return d;
  }
  const escHtml=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safeUrl=u=>/^(https?:\/\/|mailto:|#)/i.test(u||'');
  // rows of cell texts -> Markdown table; empty rows and empty columns on the right are dropped
  function tableText(rows){
    rows=rows.map(r=>r.map(c=>c.trim())).filter(r=>r.some(Boolean));
    const width=Math.max(0,...rows.map(r=>r.reduce((n,c,i)=>c?i+1:n,0)));
    if(!width) return '';
    const line=cells=>'| '+cells.join(' | ')+' |';
    const out=rows.map(r=>line(Array.from({length:width},(_,i)=>(r[i]||'').replace(/\|/g,'\\|').replace(/\s*\n\s*/g,'<br>'))));
    out.splice(1,0,line(Array(width).fill('---')));
    return out.join('\n');
  }
  // Tab-separated text (2+ lines with the same number of tabs) -> rows, otherwise null
  function tsvRows(text){
    const rows=text.replace(/\r\n?/g,'\n').replace(/\n+$/,'').split('\n').map(l=>l.split('\t'));
    return rows.length>1 && rows[0].length>1 && rows[0][0].trim() && rows.every(r=>r.length===rows[0].length) ? rows : null;
  }
  // Mermaid keeps tags such as <img> in labels; turn them into text, except <br> and class diagram <<stereotypes>>
  const safeDiagram=code=>code.replace(/<<\w+>>|<br\s*\/?>|<(?=[a-z/!])/gi,m=>m==='<'?'#lt;':m);
  // Renderer overrides for marked 12 (positional arguments). text of link/heading is already rendered HTML.
  const noteRenderer={
    code(text,lang){ return (lang||'').trim()==='mermaid' ? '<div class="mermaid">'+escHtml(text)+'</div>' : false; },  // false = default
    html(raw){ return /^<br\s*\/?>$/i.test(raw.trim()) ? '<br>' : escHtml(raw); },
    link(href,title,text){
      if(!safeUrl(href)) return text;
      return '<a href="'+escHtml(href)+'"'+(href[0]==='#'?'':' target="_blank" rel="noopener noreferrer"')+'>'+text+'</a>';
    },
    image(href,title,text){ return escHtml(text||''); },
    heading(text){ return '<p class="note-h"><strong>'+text+'</strong></p>'; }  // not h2/h3: those are the page's sections
  };
  return {META_FILE,SEP,keyOf,headingPaths,splitTag,joinTag,merge,fileName,encodeFile,decodeFile,tableText,tsvRows,safeDiagram,noteRenderer};
})();
````

- [ ] **Step 4: Run the tests**

Run: `node --test tests/notes.test.js`
Expected: `pass 9`, `fail 0`

- [ ] **Step 5: Commit**

```bash
git add tests scripts/template/js
git commit -m "Add core logic for section notes" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
```

### Task 2: Local store

**Files:**
- Create: `scripts/template/js/11_notes_store.js`
- Test: `tests/notes.test.js`

**Interfaces:**
- Consumes: `NotesCore.keyOf`
- Produces: `createNotesStore(storage, now?)` → `{PRE, DOC, read(doc), update(doc,fn) → changed, get(doc,path) → string, setText(doc,path,text), docs() → string[], resetBases(), getMeta(k), setMeta(k,v|null)}`; a note is `{path, text, base, updatedAt}`

- [ ] **Step 1: Write the failing tests.** Append to the end of `tests/notes.test.js`:

````js
// ---- store ----
function memory(){
  const m=new Map();
  return {get length(){ return m.size; },key:i=>[...m.keys()][i],getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>{ m.set(k,String(v)); },removeItem:k=>{ m.delete(k); }};
}
const D='01_a/01_x.md', E='01_a/02_y.md';
test('store: set, get, delete, list',()=>{
  const st=memory(), s=createNotesStore(st); st.setItem('tocOpen','[]');
  s.setText(D,['A'],'one'); s.setText(E,[],'two');
  assert.equal(s.get(D,['A']),'one'); assert.equal(s.get(D,['B']),'');
  assert.deepEqual(s.docs(),[D,E]);
  s.setText(E,[],'  \n'); assert.deepEqual(s.docs(),[D]);  // never synced: nothing left to delete
});
test('store: a deleted note stays until its deletion is synced',()=>{
  const s=createNotesStore(memory());
  s.update(D,()=>[{path:[],text:'t',base:'t',updatedAt:'1'}]);
  s.setText(D,[],'');
  assert.equal(s.read(D).length,1); s.resetBases(); assert.equal(s.read(D).length,0);
});
test('store: two tabs on one storage keep each other\'s notes; a full storage throws',()=>{
  const st=memory(), a=createNotesStore(st), b=createNotesStore(st);
  a.setText(D,['A'],'a'); b.setText(D,['B'],'b'); a.setText(D,['A'],'a2');
  assert.equal(b.get(D,['A']),'a2'); assert.equal(a.get(D,['B']),'b');
  st.setItem=()=>{ throw new Error('quota'); };
  assert.throws(()=>a.setText(D,['A'],'a3'));
});
````

- [ ] **Step 2: Run them and see the new ones fail**

Run: `node --test tests/notes.test.js`
Expected: FAIL (the new names are `undefined`); tests from earlier tasks still pass.

- [ ] **Step 3: Write `scripts/template/js/11_notes_store.js`**

````js
// ---- Notes, local copy. note = {path, text, base, updatedAt}; base = the text last seen on the gist ("" = none) ----
function createNotesStore(storage,now=()=>new Date().toISOString()){
  const PRE='aipc01.notes.', DOC=PRE+'doc.', {keyOf}=NotesCore;
  function read(doc){ try{ return JSON.parse(storage.getItem(DOC+doc))||[]; }catch(e){ return []; } }
  // Always re-reads first, so two tabs do not overwrite each other. Returns true if something changed.
  function update(doc,fn){
    const before=storage.getItem(DOC+doc);
    const notes=fn(read(doc)).filter(n=>n.text || n.base);  // a deleted note stays until the deletion is synced
    const after=notes.length ? JSON.stringify(notes) : null;
    if(after===before) return false;
    if(after===null) storage.removeItem(DOC+doc); else storage.setItem(DOC+doc,after);
    return true;
  }
  const store={
    PRE, DOC, read, update,
    get(doc,path){ const n=read(doc).find(n=>keyOf(n.path)===keyOf(path)); return n ? n.text : ''; },
    setText(doc,path,text){
      if(!text.trim()) text='';
      return update(doc,notes=>{
        const n=notes.find(n=>keyOf(n.path)===keyOf(path));
        if(!n) notes.push({path,text,base:'',updatedAt:now()});
        else if(n.text!==text){ n.text=text; n.updatedAt=now(); }
        return notes;
      });
    },
    docs(){
      const out=[];
      for(let i=0;i<storage.length;i++){ const k=storage.key(i); if(k.startsWith(DOC)) out.push(k.slice(DOC.length)); }
      return out.sort();
    },
    resetBases(){ store.docs().forEach(d=>update(d,notes=>notes.map(n=>({...n,base:''})))); },
    getMeta(k){ return storage.getItem(PRE+k); },
    setMeta(k,v){ if(v==null) storage.removeItem(PRE+k); else storage.setItem(PRE+k,v); }
  };
  return store;
}
````

- [ ] **Step 4: Run the tests**

Run: `node --test tests/notes.test.js`
Expected: `pass 12`, `fail 0`

- [ ] **Step 5: Commit**

```bash
git add tests scripts/template/js
git commit -m "Add local store for section notes" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
```

### Task 3: Gist client

**Files:**
- Create: `scripts/template/js/12_notes_gist.js`
- Test: `tests/notes.test.js`

**Interfaces:**
- Consumes: `NotesCore.META_FILE`
- Produces: `GistError` with `kind` (`network|auth|scope|rate|missing|other`), `status`, `retryAt` (ms); `createGistClient(token, fetchFn?, now?)` → `{find() → id|null, create() → id, get(id) → gist, update(id, files) → gist}`

- [ ] **Step 1: Write the failing tests.** Append to the end of `tests/notes.test.js`:

````js
// ---- gist client and sync against a fake GitHub ----
function github(){
  const g={gists:[],log:[],before:null,fail:null,clock:0,
    stamp:()=>new Date(Date.UTC(2026,0,1)+1000*g.clock++).toISOString(),
    add(files,extra={}){ const x={id:'g'+(g.gists.length+1),created_at:g.stamp(),updated_at:g.stamp(),files:{},...extra}; put(x,files); g.gists.push(x); return x; },
    async fetch(url,o){
      g.log.push({url,...o}); if(g.before) await g.before(o.method,url);
      if(g.fail==='offline') throw new TypeError('Failed to fetch');
      if(g.fail) return reply(g.fail.status,{message:g.fail.message||''},g.fail.headers);
      const u=new URL(url), id=u.pathname.split('/')[2], body=o.body&&JSON.parse(o.body);
      if(o.method==='GET' && !id){ const p=+u.searchParams.get('page'); return reply(200,g.gists.slice((p-1)*100,p*100)); }
      if(o.method==='POST') return reply(201,g.add(body.files));
      const x=g.gists.find(x=>x.id===id); if(!x) return reply(404,{});
      if(o.method==='PATCH'){ put(x,body.files); x.updated_at=g.stamp(); }
      return reply(200,x);
    }};
  const put=(x,files)=>Object.entries(files).forEach(([n,f])=>{ x.files[n]={content:f.content,truncated:false}; });
  const reply=(status,data,headers={})=>new Response(JSON.stringify(data),{status,headers});
  return g;
}
const META={[C.META_FILE]:{content:'{}'}};
const kind=k=>e=>e instanceof GistError && e.kind===k;

test('client: finds the oldest marked gist across pages, never puts the token in the URL',async()=>{
  const g=github(); for(let i=0;i<130;i++) g.add({'x.txt':{content:''}});
  g.add(META,{created_at:'2026-05-01T00:00:00Z'}); const old=g.add(META,{created_at:'2025-05-01T00:00:00Z'});
  assert.equal(await createGistClient('SECRET',g.fetch).find(),old.id);
  assert.equal(g.log.length,2);
  g.log.forEach(r=>{ assert.ok(!r.url.includes('SECRET')); assert.ok(r.url.startsWith('https://api.github.com/')); assert.equal(r.headers.Authorization,'Bearer SECRET'); });
});
test('client: creates a secret gist',async()=>{
  const g=github(); await createGistClient('t',g.fetch).create();
  assert.equal(JSON.parse(g.log[0].body).public,false);
});
test('client: error kinds',async()=>{
  const g=github(), c=createGistClient('SECRET',g.fetch,()=>1000);
  const get=async f=>{ g.fail=f; try{ await c.get('g1'); }catch(e){ assert.ok(!e.message.includes('SECRET')); return e; } };
  assert.equal((await get('offline')).kind,'network');
  assert.equal((await get({status:502})).kind,'network');
  assert.equal((await get({status:401})).kind,'auth');
  assert.equal((await get({status:403})).kind,'scope');
  assert.equal((await get({status:404})).kind,'missing');
  assert.equal((await get({status:422})).kind,'other');
  const r=await get({status:403,headers:{'x-ratelimit-remaining':'0','x-ratelimit-reset':'99'}});
  assert.equal(r.kind,'rate'); assert.equal(r.retryAt,99000);
  assert.equal((await get({status:429,headers:{'retry-after':'7'}})).retryAt,8000);
  assert.equal((await get({status:403,message:'secondary rate limit'})).retryAt,61000);
  g.fail={status:404}; await assert.rejects(c.create(),kind('scope'));
});
````

- [ ] **Step 2: Run them and see the new ones fail**

Run: `node --test tests/notes.test.js`
Expected: FAIL (the new names are `undefined`); tests from earlier tasks still pass.

- [ ] **Step 3: Write `scripts/template/js/12_notes_gist.js`**

````js
// ---- Notes, GitHub Gist client. The token is only ever sent in a header to api.github.com ----
class GistError extends Error{
  // kind: network | auth | scope | rate | missing | other
  constructor(kind,status=0,retryAt=0){ super('gist: '+kind+(status?' ('+status+')':'')); this.kind=kind; this.status=status; this.retryAt=retryAt; }
}
function createGistClient(token,fetchFn=(...a)=>fetch(...a),now=()=>Date.now()){
  const {META_FILE}=NotesCore;
  async function call(method,path,body){
    let res;
    try{
      res=await fetchFn('https://api.github.com'+path,{method,cache:'no-store',  // GitHub allows caching for 60 s
        headers:{Authorization:'Bearer '+token,Accept:'application/vnd.github+json',...(body?{'Content-Type':'application/json'}:{})},
        body:body?JSON.stringify(body):undefined});
      if(res.ok) return await res.json();
    }catch(e){ throw new GistError('network'); }
    const s=res.status, h=n=>res.headers.get(n);
    if(s===401) throw new GistError('auth',s);
    if(s===403 || s===429){
      if(h('retry-after')) throw new GistError('rate',s,now()+h('retry-after')*1000);
      if(h('x-ratelimit-remaining')==='0') throw new GistError('rate',s,h('x-ratelimit-reset')*1000);
      const msg=await res.text().catch(()=>'');
      if(s===429 || /rate limit/i.test(msg)) throw new GistError('rate',s,now()+60000);
      throw new GistError('scope',s);
    }
    if(s===404) throw new GistError('missing',s);
    throw new GistError(s>=500?'network':'other',s);
  }
  return {
    async find(){  // id of the oldest gist holding our marker file, or null
      const hits=[];
      for(let page=1;;page++){
        const list=await call('GET','/gists?per_page=100&page='+page);
        hits.push(...list.filter(g=>g.files && META_FILE in g.files));
        if(list.length<100) break;
      }
      hits.sort((a,b)=>a.created_at<b.created_at?-1:1);
      return hits.length ? hits[0].id : null;
    },
    async create(){
      try{
        return (await call('POST','/gists',{description:'AIP-C01 study notes (synced by the site)',public:false,
          files:{[META_FILE]:{content:JSON.stringify({app:'aip-c01-notes',v:1})}}})).id;
      }catch(e){ throw e.kind==='missing' ? new GistError('scope',404) : e; }  // GitHub answers 404 when the scope is missing
    },
    get(id){ return call('GET','/gists/'+encodeURIComponent(id)); },
    update(id,files){ return call('PATCH','/gists/'+encodeURIComponent(id),{files}); }
  };
}
````

- [ ] **Step 4: Run the tests**

Run: `node --test tests/notes.test.js`
Expected: `pass 15`, `fail 0`

- [ ] **Step 5: Commit**

```bash
git add tests scripts/template/js
git commit -m "Add GitHub Gist client for section notes" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
```

### Task 4: Sync

**Files:**
- Create: `scripts/template/js/13_notes_sync.js`
- Test: `tests/notes.test.js`

**Interfaces:**
- Consumes: everything from Tasks 1–3, and `github()`, `META`, `kind` from the Task 3 tests
- Produces: `createNotesSync({store, makeClient, isEditing?, onStatus?, onChange?, now?, delay?})` → `{run(), schedule(ms?), connect(token), disconnect(), status}`; `status` is `{state: off|syncing|ok|pending|error, kind?, retryAt?, bad?}`

- [ ] **Step 1: Write the failing tests.** Append to the end of `tests/notes.test.js`:

````js
function device(g,opt={}){
  const store=createNotesStore(memory()), d={store,edit:null,seen:[]};
  d.sync=createNotesSync({store,makeClient:t=>createGistClient(t,g.fetch),delay:5,onStatus:s=>d.seen.push(s),
    isEditing:(doc,p)=>!!d.edit && d.edit[0]===doc && C.keyOf(d.edit[1])===C.keyOf(p),...opt});
  return d;
}
test('sync: a note, an edit and a deletion travel between two devices',async()=>{
  const g=github(), a=device(g), b=device(g);
  a.store.setText(D,['A'],'one'); await a.sync.connect('t'); await b.sync.connect('t');
  assert.equal(g.gists.length,1); assert.equal(b.store.get(D,['A']),'one');
  b.store.setText(D,['A'],'two'); await b.sync.run(); await a.sync.run(); assert.equal(a.store.get(D,['A']),'two');
  a.store.setText(D,['A'],''); await a.sync.run(); await b.sync.run(); assert.equal(b.store.get(D,['A']),'');
  assert.deepEqual([a.store.docs(),b.store.docs()],[[],[]]); assert.equal(a.sync.status.state,'ok');
});
test('sync: nothing to send means no PATCH',async()=>{
  const g=github(), a=device(g); a.store.setText(D,[],'x'); await a.sync.connect('t');
  const n=g.log.filter(r=>r.method==='PATCH').length; await a.sync.run();
  assert.equal(g.log.filter(r=>r.method==='PATCH').length,n);
});
test('sync: conflicting edits are both kept and the devices converge',async()=>{
  const g=github(), a=device(g), b=device(g);
  a.store.setText(D,[],'0'); await a.sync.connect('t'); await b.sync.connect('t');
  a.store.setText(D,[],'from a'); b.store.setText(D,[],'from b');
  await a.sync.run(); await b.sync.run(); await a.sync.run();
  assert.equal(a.store.get(D,[]),'from a\n\n'+C.SEP+'\n\nfrom b'); assert.equal(b.store.get(D,[]),a.store.get(D,[]));
});
test('sync: a failed push does not merge the same conflict twice',async()=>{
  const g=github(), a=device(g), b=device(g);
  a.store.setText(D,[],'0'); await a.sync.connect('t'); await b.sync.connect('t');
  a.store.setText(D,[],'A'); await a.sync.run(); b.store.setText(D,[],'B');
  g.before=m=>{ g.fail = m==='PATCH' ? 'offline' : null; };
  await b.sync.run(); assert.equal(b.sync.status.state,'pending'); await b.sync.run();
  g.before=null; g.fail=null; await b.sync.run();
  assert.equal(b.store.get(D,[]).split(C.SEP).length,2); assert.equal(b.sync.status.state,'ok');
});
test('sync: text typed while a push is running is sent by the next run',async()=>{
  const g=github(), a=device(g); await a.sync.connect('t');
  a.store.setText(D,[],'one'); g.before=m=>{ if(m==='PATCH'){ g.before=null; a.store.setText(D,[],'one two'); } };
  await a.sync.run(); assert.equal(a.store.get(D,[]),'one two');
  await a.sync.run(); const b=device(g); await b.sync.connect('t'); assert.equal(b.store.get(D,[]),'one two');
});
test('sync: a note being edited is left alone until the editor closes, other notes still sync',async()=>{
  const g=github(), a=device(g), b=device(g);
  a.store.setText(D,[],'0'); await a.sync.connect('t'); await b.sync.connect('t');
  a.store.setText(D,[],'from a'); await a.sync.run();
  b.edit=[D,[]]; b.store.setText(D,[],'from b'); b.store.setText(D,['S'],'other'); await b.sync.run(); await b.sync.run();
  assert.equal(b.store.get(D,[]),'from b');
  await a.sync.run(); assert.equal(a.store.get(D,[]),'from a'); assert.equal(a.store.get(D,['S']),'other');
  b.edit=null; await b.sync.run(); assert.equal(b.store.get(D,[]),'from a\n\n'+C.SEP+'\n\nfrom b');
});
test('sync: broken or truncated files are reported and never overwritten',async()=>{
  const g=github(), a=device(g), x=g.add({...META,[C.fileName(D)]:{content:'{oops'},[C.fileName(E)]:{content:'{}'}});
  x.files[C.fileName(E)].truncated=true;
  a.store.setText(D,[],'mine'); a.store.setText('01_a/03_z.md',[],'fine'); await a.sync.connect('t');
  assert.equal(x.files[C.fileName(D)].content,'{oops'); assert.equal(a.store.get(D,[]),'mine');
  assert.deepEqual(a.sync.status,{state:'error',kind:'broken',bad:[C.fileName(D),C.fileName(E)]});
  assert.ok(x.files['01_a__03_z.json']);
});
test('sync: a file missing from the gist is uploaded again, not taken as a deletion',async()=>{
  const g=github(), a=device(g); a.store.setText(D,[],'x'); await a.sync.connect('t');
  delete g.gists[0].files[C.fileName(D)]; await a.sync.run();
  assert.equal(a.store.get(D,[]),'x'); assert.ok(g.gists[0].files[C.fileName(D)]);
});
test('sync: an answer older than the last one seen is ignored',async()=>{
  const g=github(), a=device(g); a.store.setText(D,[],'one'); await a.sync.connect('t');
  const old=structuredClone(g.gists[0]); a.store.setText(D,[],'two'); await a.sync.run();
  const cur=g.gists[0]; g.gists[0]=old; await a.sync.run(); assert.equal(a.store.get(D,[]),'two');
  g.gists[0]=cur; await a.sync.run(); assert.equal(a.sync.status.state,'ok');
});
test('sync: a bad token or a deleted gist stops syncing and keeps the notes; connect recovers',async()=>{
  const g=github(), a=device(g); a.store.setText(D,[],'x'); await a.sync.connect('t');
  g.fail={status:401}; await a.sync.run(); const n=g.log.length; await a.sync.run();
  assert.equal(g.log.length,n); assert.equal(a.sync.status.kind,'auth'); assert.equal(a.store.get(D,[]),'x');
  g.fail=null; g.gists=[]; await a.sync.connect('t2');
  assert.equal(a.sync.status.state,'ok'); assert.ok(g.gists[0].files[C.fileName(D)]);
});
test('sync: waits for the rate limit; failed connect changes nothing; disconnect keeps notes and gist id',async()=>{
  const g=github(); let t=0; const a=device(g,{now:()=>t}); a.store.setText(D,[],'x');
  g.fail={status:401}; await assert.rejects(a.sync.connect('bad'),kind('auth')); assert.equal(a.store.getMeta('token'),null);
  g.fail=null; await a.sync.connect('t');
  g.fail={status:403,headers:{'x-ratelimit-remaining':'0','x-ratelimit-reset':'60'}}; await a.sync.run();
  g.fail=null; const n=g.log.length; await a.sync.run(); assert.equal(g.log.length,n);
  t=61000; await a.sync.run(); assert.equal(a.sync.status.state,'ok');
  a.sync.disconnect(); assert.equal(a.store.getMeta('token'),null); assert.ok(a.store.getMeta('gistId')); assert.equal(a.store.get(D,[]),'x');
});
test('sync: schedule sends once after typing stops; without a token it does nothing',async()=>{
  const g=github(), a=device(g); a.sync.schedule(); await new Promise(r=>setTimeout(r,20)); assert.equal(g.log.length,0);
  await a.sync.connect('t'); a.store.setText(D,[],'x'); a.sync.schedule(); a.sync.schedule(); assert.equal(a.sync.status.state,'pending');
  await new Promise(r=>setTimeout(r,60)); assert.equal(g.log.filter(r=>r.method==='PATCH').length,1); assert.equal(a.sync.status.state,'ok');
});
````

- [ ] **Step 2: Run them and see the new ones fail**

Run: `node --test tests/notes.test.js`
Expected: FAIL (the new names are `undefined`); tests from earlier tasks still pass.

- [ ] **Step 3: Write `scripts/template/js/13_notes_sync.js`**

````js
// ---- Notes, sync: pull the gist, merge note by note, push the changed files ----
// status = {state: off | syncing | ok | pending | error, kind, retryAt, bad: [file names left alone]}
function createNotesSync({store,makeClient,isEditing=()=>false,onStatus=()=>{},onChange=()=>{},now=()=>Date.now(),delay=3000}){
  const {keyOf,merge,fileName,encodeFile,decodeFile}=NotesCore;
  let timer=0, running=null, again=false, blocked=null, retryAt=0, status={state:'off'};
  const setStatus=s=>{ status=s; onStatus(s); };
  function fail(e){
    if(!(e instanceof GistError)){ console.error(e); setStatus({state:'error',kind:'local'}); return; }
    if(e.kind==='network'){ setStatus({state:'pending',kind:'network'}); return; }
    if(e.kind==='rate'){ retryAt=e.retryAt; setStatus({state:'pending',kind:'rate',retryAt}); return; }
    blocked=e.kind; setStatus({state:'error',kind:e.kind});  // needs the user: stop until connect()
  }
  function mergeDoc(doc,remoteNotes,fileMissing){
    const remote=new Map(remoteNotes.map(n=>[keyOf(n.path),n])), out=[], settled=new Map(); let push=false;
    const changed=store.update(doc,notes=>{
      const local=new Map(notes.map(n=>[keyOf(n.path),n]));
      new Set([...local.keys(),...remote.keys()]).forEach(k=>{
        const r=remote.get(k), R=r?r.text:'', path=JSON.parse(k);
        let n=local.get(k);
        if(!n){ n={path,text:'',base:'',updatedAt:r.updatedAt}; notes.push(n); }
        // The site never removes files, so a missing file is not a deletion: upload again
        const m=merge(fileMissing?'':n.base,n.text,R);
        if(m!==n.text && isEditing(doc,path)){ if(r) out.push(r); return; }  // do not touch the box being typed in
        if(m!==n.text) n.updatedAt = m===R && r ? r.updatedAt : new Date(now()).toISOString();
        settled.set(k,m);
        n.text=m; n.base=R;  // R is now merged in; a failed push must not merge it a second time
        if(m!==R) push=true;
        if(m) out.push({path,text:m,updatedAt:n.updatedAt});
      });
      return notes;
    });
    return {changed,push,out,settled};
  }
  async function once(){
    const token=store.getMeta('token'), id=store.getMeta('gistId');
    if(!token || !id){ setStatus({state:'off'}); return; }
    if(blocked) return;
    if(now()<retryAt){ setStatus({state:'pending',kind:'rate',retryAt}); return; }
    setStatus({state:'syncing'});
    const same=()=>store.getMeta('token')===token && store.getMeta('gistId')===id;
    const client=makeClient(token), gist=await client.get(id);
    if(!same()) return;
    if(gist.truncated){ setStatus({state:'error',kind:'broken',bad:[]}); return; }
    // A lagging replica may answer with a version older than the one already merged: ignore it
    if(gist.updated_at<(store.getMeta('remoteAt')||'')){ setStatus({state:'pending',kind:'network'}); return; }
    const bad=[], remote=new Map();
    Object.entries(gist.files).forEach(([name,f])=>{
      if(name===NotesCore.META_FILE) return;
      try{ if(f.truncated) throw new Error('truncated'); const d=decodeFile(name,f.content); remote.set(d.doc,d.notes); }
      catch(e){ bad.push(name); }
    });
    const files={}, sent=[], changed=[];
    new Set([...store.docs(),...remote.keys()]).forEach(doc=>{
      if(bad.includes(fileName(doc))) return;
      const r=mergeDoc(doc,remote.get(doc)||[],!remote.has(doc));
      if(r.changed) changed.push(doc);
      if(r.push){ files[fileName(doc)]={content:encodeFile(doc,r.out)}; sent.push([doc,r.settled]); }
    });
    store.setMeta('remoteAt',gist.updated_at);
    if(changed.length) onChange(changed);
    if(sent.length){
      const res=await client.update(id,files);
      if(store.getMeta('gistId')!==id) return;
      // Text typed while the request was running differs from base, so it goes out next time.
      // Notes skipped because they are being edited are not in settled and keep their old base.
      sent.forEach(([doc,settled])=>store.update(doc,notes=>notes.map(n=>{
        const k=keyOf(n.path); return settled.has(k) ? {...n,base:settled.get(k)} : n;
      })));
      store.setMeta('remoteAt',res.updated_at);
    }
    if(!same()) return;
    store.setMeta('lastSync',new Date(now()).toISOString());
    setStatus(bad.length ? {state:'error',kind:'broken',bad} : {state:'ok'});
  }
  function run(){
    clearTimeout(timer); timer=0;
    if(running){ again=true; return running; }
    running=(async()=>{
      do{ again=false; try{ await once(); }catch(e){ fail(e); } }while(again);
      running=null;
    })();
    return running;
  }
  return {
    run,
    schedule(ms=delay){
      if(!store.getMeta('token')) return;
      if(status.state==='ok') setStatus({state:'pending'});
      clearTimeout(timer); timer=setTimeout(run,ms);
    },
    async connect(token){  // rejects with GistError; the stored connection is changed only on success
      if(running) await running;
      const client=makeClient(token), id=await client.find()||await client.create();
      if(id!==store.getMeta('gistId')){ store.resetBases(); store.setMeta('remoteAt',null); store.setMeta('gistId',id); }
      store.setMeta('token',token); blocked=null; retryAt=0;
      return run();
    },
    disconnect(){ clearTimeout(timer); store.setMeta('token',null); blocked=null; setStatus({state:'off'}); },
    get status(){ return status; }
  };
}
````

- [ ] **Step 4: Run the tests**

Run: `node --test tests/notes.test.js`
Expected: `pass 27`, `fail 0`

- [ ] **Step 5: Commit**

```bash
git add tests scripts/template/js
git commit -m "Add gist sync with three-way merge for section notes" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
```

### Task 5: UI and wiring

**Files:**
- Create: `scripts/template/js/14_notes_ui.js`, `scripts/template/css/06_notes.css`
- Modify: `scripts/template/page.html`, `scripts/template/js/01_setup.js`, `04_nav.js`, `07_page.js`, `20_main.js`

**Interfaces:**
- Consumes: Tasks 1–4; existing globals `DATA`, `PAGES`, `cur`, `heads`
- Produces: `attachNotes(art,p)`, `markNotes()`, `drawNoteStatus()`, `notesSync`, used by the edits in Step 3

- [ ] **Step 1: Write the browser check** as `e2e.js` in a temporary folder outside the repo. It replaces api.github.com with a fake, so no token is needed:

````js
// usage: node e2e.js <puppeteer-core dir> <project root> <screenshot dir>
const pp=require(process.argv[2]), path=require('path'), {pathToFileURL}=require('url');
const root=path.resolve(process.argv[3]), shots=path.resolve(process.argv[4]);
const URL0=pathToFileURL(path.join(root,'index.html')).href, S=ms=>new Promise(r=>setTimeout(r,ms));
let bad=0; const ok=(c,m)=>{ console.log((c?'ok   ':'FAIL ')+m); if(!c) bad++; };
const gists=[]; let clock=0; const stamp=()=>new Date(Date.UTC(2026,0,1)+1000*clock++).toISOString();
const put=(x,f)=>Object.entries(f).forEach(([n,v])=>{ x.files[n]={content:v.content,truncated:false}; });
async function dev(b,w,h){
  const ctx=await b.createBrowserContext(), p=await ctx.newPage();
  await p.setViewport(w<500 ? {width:w,height:h,isMobile:true,hasTouch:true,deviceScaleFactor:1} : {width:w,height:h}); p.errs=[];
  p.on('pageerror',e=>p.errs.push(e.message));
  p.on('console',m=>{ if(m.type()==='error') p.errs.push(m.text()); });
  await p.emulateMediaFeatures([{name:'prefers-color-scheme',value:'light'}]);
  p.on('requestfailed',r=>{ if(r.url().startsWith('file:')) p.errs.push('missing '+r.url()); });
  await p.setRequestInterception(true);
  p.on('request',r=>{
    const u=r.url(); if(!u.startsWith('https://api.github.com')) return r.continue();
    const cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'authorization,content-type','Access-Control-Allow-Methods':'GET,POST,PATCH'};
    const rep=(status,d)=>r.respond({status,headers:cors,contentType:'application/json',body:JSON.stringify(d)});
    if(r.method()==='OPTIONS') return rep(200,{});
    if(p.offline) return r.abort();
    const id=new URL(u).pathname.split('/')[2], body=r.postData()&&JSON.parse(r.postData());
    if(r.method()==='POST'){ const x={id:'g1',created_at:stamp(),updated_at:stamp(),files:{}}; put(x,body.files); gists.push(x); return rep(201,x); }
    if(!id) return rep(200,gists);
    const x=gists.find(g=>g.id===id); if(!x) return rep(404,{});
    if(r.method()==='PATCH'){ put(x,body.files); x.updated_at=stamp(); }
    return rep(200,x);
  });
  await p.goto(URL0,{waitUntil:'networkidle2'}); return p;
}
const go=async(p,h)=>{ await p.evaluate(h=>{ location.hash=h; },h); await S(700); };
const shot=(p,n)=>p.screenshot({path:path.join(shots,n)});
const DOC='03_agentic_ai/03_amazon_bedrock_agentcore.md';
(async()=>{
  const b=await pp.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  const a=await dev(b,1400,900), m=await dev(b,390,844);
  const mis=await a.evaluate(()=>PAGES.filter(p=>p.ch>=0).filter(p=>{ const d=document.createElement('div'); d.innerHTML=marked.parse(p.md); return d.querySelectorAll('h2,h3').length!==notePaths.get(p.id).length; }).map(p=>p.id));
  ok(mis.length===0,'heading/path count equal on all pages '+mis);
  await go(a,DOC);
  const o0=await a.$$eval('#otl a',l=>l.map(x=>x.textContent).join('|'));
  ok(o0.length>0 && !o0.includes('📝'),'outline text clean');
  await a.click('#s0 .note-btn');
  await a.keyboard.type('# big\n**強調**です <img src=x onerror=window.pwn=1> [bad](javascript:alert(1)) [g](https://example.com)\n- x');
  await a.keyboard.press('ArrowLeft'); await a.keyboard.press('ArrowRight'); await S(200);
  ok(decodeURIComponent(await a.evaluate(()=>location.hash)).includes(DOC),'arrow keys stay on page while typing');
  await a.keyboard.press('Escape'); await S(200);
  const html=await a.$eval('#s0 + .note .note-view',e=>e.innerHTML); console.log(html);
  ok(!/<img|href="javascript|<h1/.test(html) && !(await a.evaluate(()=>window.pwn)),'note is sanitised');
  ok(await a.$eval('#otl a[data-k="0"]',e=>'note' in e.dataset) && await a.$eval('#nav a.active',e=>'note' in e.dataset),'toc marks');
  await shot(a,'pc.png');
  await a.click('h1 .note-btn').catch(()=>{}); await a.click('article h1 .note-btn');
  if(!(await a.$('article h1 + .note textarea'))) await a.click('article h1 .note-btn');
  await a.keyboard.type('page note'); await a.reload({waitUntil:'networkidle2'}); await S(500);
  ok((await a.$$('.note:not([hidden])')).length===2,'both notes survive reload (without blur)');
  const conn=async p=>{
    await p.evaluate(()=>document.getElementById('nsync').click()); await p.type('#nsdlg input','tok'); await p.click('#nsdlg [type=submit]'); await S(500);
    await shot(p,p===a?'dialog.png':'phone_dialog.png');
    const t=await p.$eval('#nsdlg .st',e=>e.textContent); await p.click('#nsdlg .close'); return t;
  };
  ok((await conn(a)).includes('同期済み'),'connected');
  ok((await a.$eval('#nsync',e=>e.textContent)).includes('同期済み'),'sidebar status');
  ok((await conn(m)).includes('同期済み'),'phone connected');
  await go(m,DOC); ok((await m.$$('.note:not([hidden])')).length===2,'phone received notes'); await shot(m,'phone.png');
  ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'phone: no sideways scroll');
  a.offline=true; await go(a,DOC);
  await a.click('article h1 .note-btn'); await a.keyboard.press('End'); await a.keyboard.type(' A'); await a.keyboard.press('Escape');
  await m.click('article h1 .note-btn'); await m.keyboard.press('End'); await m.keyboard.type(' B'); await m.keyboard.press('Escape'); await S(900);
  ok(/同期待ち/.test(await a.evaluate(()=>noteStatusText(notesSync.status))),'offline = pending');
  a.offline=false; await a.evaluate(()=>notesSync.run()); await S(200);
  const conf=await a.$eval('article h1 + .note .note-view',e=>e.textContent);
  ok(/page note B[\s\S]*競合[\s\S]*page note A/.test(conf),'conflict keeps both: '+conf);
  await a.click('#s0 .note-btn'); await a.$eval('#s0 + .note textarea',t=>t.select()); await a.keyboard.press('Backspace'); await a.keyboard.press('Escape'); await S(100);
  ok(await a.$eval('#s0 + .note',e=>e.hidden),'emptied note is gone');
  await a.evaluate(d=>{ notes.setText(d,['Old'],'lost one'); },DOC); await go(a,''); await go(a,DOC);
  ok(/見つからない[\s\S]*Old[\s\S]*lost one/.test(await a.$eval('#nlost',e=>e.textContent)),'note of a renamed heading is shown at the end of the page');
  await a.evaluate(()=>document.querySelector('#nlost .note-btn').click()); await a.keyboard.type('!'); await a.keyboard.press('Escape'); await S(100);
  ok((await a.$eval('#nlost',e=>e.textContent)).includes('!'),'and can be edited');
  await a.evaluate(()=>document.getElementById('nsync').click()); await a.keyboard.press('Tab'); await a.keyboard.press('ArrowRight'); await S(100);
  ok(decodeURIComponent(await a.evaluate(()=>location.hash)).includes(DOC),'arrows idle while the dialog is open'); await a.keyboard.press('Escape');
  await go(a,''); ok((await a.$$('.toc-doc a[data-note]')).length>=1,'global toc mark');
  const last=await a.evaluate(()=>PAGES[PAGES.length-1].id); await go(a,last); ok((await a.$$('#pager a.next')).length===0,'last doc has no next');
  await go(a,DOC); await a.type('#q','agent'); await S(400); ok((await a.$$('#doc mark')).length>0,'site search works with notes');
  await a.emulateMediaType('print');
  ok(await a.$$eval('.note-btn',l=>l.every(e=>getComputedStyle(e).display==='none')) && await a.$eval('article h1 + .note',e=>getComputedStyle(e).display!=='none'),'print: buttons hidden, notes kept');
  await a.emulateMediaType('screen');
  await a.emulateMediaFeatures([{name:'prefers-color-scheme',value:'dark'}]); await a.click('article h1 .note-btn'); await S(100); await shot(a,'dark.png');
  // tables and diagrams
  await a.keyboard.press('Escape'); await a.emulateMediaFeatures([{name:'prefers-color-scheme',value:'light'}]); await a.evaluate(()=>{ document.getElementById('q').value=''; runSearch(''); });
  const D2='04_operational_efficiency_and_optimization/01_token_efficiency.md'; await go(a,D2); await a.click('article h1 .note-btn');
  await a.keyboard.type('memo');
  for(const n of [1,2]) await a.click('.note-bar button[title^='+(n===1?'表':'図')+']');
  await S(100); await a.keyboard.press('Escape'); await S(1200);
  ok(await a.$eval('article h1 + .note',e=>e.querySelectorAll('tr').length===3 && !!e.querySelector('.mermaid svg')),'table and diagram buttons');
  await shot(a,'table_diagram.png');
  await a.click('article h1 + .note .mermaid svg'); await S(200); ok(await a.evaluate(()=>zoom.open && !noteEdit),'click on a diagram zooms it'); await a.evaluate(()=>zoom.close());
  await a.evaluate(d=>{ notes.setText(d,[],'```mermaid\nflowchart LR\n A["<img src=x onerror=window.pwn=2>x"] --> B\n click B href "javascript:window.pwn=3"\n```\n\n```mermaid\nflowchart LR\n A[[[\n```'); refreshNotes(); },D2); await S(1200);
  const h2=await a.$eval('article h1 + .note',e=>e.innerHTML);
  const unsafe=await a.$eval('article h1 + .note',e=>[...e.querySelectorAll('*')].filter(x=>/^(img|script|iframe)$/i.test(x.tagName) || [...x.attributes].some(t=>/^on/i.test(t.name) || /javascript:/i.test(t.value))).map(x=>x.outerHTML.slice(0,120)));
  ok(!unsafe.length && !(await a.evaluate(()=>window.pwn)),'diagram is sanitised '+unsafe);
  ok(h2.includes('図の書き方に誤り') && !(await a.$('body > [id^=dnm]')),'broken diagram shows its code');
  await go(a,''); await go(a,D2); await S(2500);
  ok(await a.evaluate(()=>{ const l=[...document.querySelectorAll('#doc .mermaid')].filter(n=>!n.closest('.note')); return l.length>0 && l.every(n=>n.querySelector('svg') && !/Syntax error/.test(n.textContent)); }),'page diagrams still drawn');
  // pasting tables
  const paste=async (html,plain)=>{
    await a.keyboard.press('Escape'); await a.evaluate(d=>{ notes.setText(d,[],''); refreshNotes(); },D2); await a.click('article h1 .note-btn');
    const used=await a.evaluate((html,plain)=>{ const d=new DataTransfer(); if(html) d.setData('text/html',html); d.setData('text/plain',plain);
      return !document.querySelector('.note textarea').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true})); },html,plain);
    const text=await a.$eval('.note textarea',t=>t.value.trim()); return {used,text};
  };
  const xl='<html><head><style>td{color:red}</style></head><body><table><col width=64><tr><td colspan=2>Title</td><td>C</td></tr><tr><td rowspan=2>r</td><td><b>1</b></td><td>a<br>b</td></tr><tr><td>2</td><td>x|y</td></tr></table></body></html>';
  let r=await paste(xl,'x'); ok(r.used && r.text==='| Title |  | C |\n| --- | --- | --- |\n| r | **1** | a<br>b |\n|  | 2 | x\\|y |','paste from Excel, merged cells: '+JSON.stringify(r.text));
  await a.keyboard.press('Escape'); await S(100); ok((await a.$$('article h1 + .note tr')).length===3 && !!(await a.$('article h1 + .note td br')),'pasted table is drawn');
  await a.screenshot({path:path.join(shots,'paste.png')});
  r=await paste('<p>Intro</p><table><tr><th>A</th><th>B</th></tr><tr><td><img src=x onerror=window.pwn=4>1</td><td>2</td></tr></table><p>End</p>','x'); ok(r.text==='Intro\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\nEnd','paste from a web page keeps the text around'); 
  r=await paste('','A\tB\n1\t2'); ok(r.used && r.text.startsWith('| A | B |'),'paste tab-separated text');
  await a.keyboard.down('Control'); await a.keyboard.press('z'); await a.keyboard.up('Control'); ok((await a.$eval('.note textarea',t=>t.value))==='','Ctrl+Z undoes the paste');
  r=await paste('<table><tr><td>only</td></tr></table>','only'); ok(!r.used,'single cell: normal paste');
  r=await paste('<p>plain <b>text</b></p>','plain text'); ok(!r.used,'no table: normal paste');
  await a.keyboard.press('Escape');
  // UX: toolbar, live preview, tag, state, fold, delete + undo, hover button
  const set=t=>a.evaluate((d,t)=>{ notes.setText(d,[],t); refreshNotes(); },D2,t), raw=()=>a.evaluate(d=>notes.get(d,[]),D2), N='article h1 + .note ';
  await set(''); await a.mouse.move(700,700); await S(300);
  ok(await a.$eval('#s0 .note-btn',e=>getComputedStyle(e).opacity)==='0','button hidden until hover'); await a.hover('#s0'); await S(300);
  ok(await a.$eval('#s0 .note-btn',e=>getComputedStyle(e).opacity)==='0.6','button shown on hover');
  await a.click('article h1 .note-btn'); await a.keyboard.type('key'); await a.$eval(N+'textarea',t=>t.select());
  await a.keyboard.down('Control'); await a.keyboard.press('b'); await a.keyboard.up('Control'); ok(await raw()==='**key**','Ctrl+B');
  await a.click('.note-bar button[title^=太字]'); ok(await raw()==='key','bold off again');
  await a.click('.note-bar button[title=マーカー]'); await a.click('.note-bar button[title=箇条書き]'); ok(await raw()==='- ==key==','marker and list: '+await raw());
  await S(400); ok(await a.$eval(N+'.note-prev .hl',e=>e.textContent)==='key','live preview');
  await a.focus(N+'.note-tag'); ok(await a.$(N+'textarea')!==null,'choosing a tag keeps the editor open');
  await a.select(N+'.note-tag','review'); ok((await raw()).startsWith('<!--tag:review-->'),'tag saved');
  ok(await a.$eval('#nav a.active',e=>e.dataset.note)==='review','tag mark in the sidebar');
  await a.focus(N+'textarea'); await a.keyboard.down('Control'); await a.keyboard.press('End'); await a.keyboard.up('Control'); await a.click('.note-bar button[title^=図]'); await S(1200); await shot(a,'edit.png');
  ok((await a.$eval(N+'.note-state',e=>e.textContent)).length>0,'state text');
  await a.click('.note-bar button[title^=編集を終える]'); await S(200); ok(!(await a.$(N+'textarea')) && !!(await a.$(N+'.note-view .hl')),'done button');
  await a.click(N+'.note-fold'); await go(a,''); await go(a,D2); ok(await a.$eval(N,e=>e.classList.contains('folded') && e.querySelector('.note-sum').textContent==='key'),'fold is remembered'); await shot(a,'folded.png');
  await a.click(N+'.note-head button:last-child'); await S(100); ok(await raw()==='','delete'); await shot(a,'toast.png');
  await a.click('#ntoast button'); await S(100); ok((await raw()).startsWith('<!--tag:review-->\n- ==key=='),'undo delete');
  await set('x\n'.repeat(30)); await go(a,''); await a.evaluate(()=>notes.setMeta('fold',null)); await go(a,D2); ok(await a.$eval(N,e=>e.classList.contains('folded')),'long note starts folded');
  await go(m,D2); ok(await m.$eval('#s0 .note-btn',e=>getComputedStyle(e).opacity)==='0.35','touch screen: button always visible');
  await m.evaluate(d=>{ notes.setText(d,[],'<!--tag:important-->\n**RAG** ==検索==\n\n| 項目 | 内容 |\n|---|---|\n| RAG | 検索 |'); refreshNotes(); },D2); await S(300); await shot(m,'phone_view.png');
  await m.click('article h1 .note-btn'); await S(400); await shot(m,'phone_edit.png'); ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'phone editor: no sideways scroll');
  const errs=[...a.errs,...m.errs].filter(e=>!/ERR_FAILED/.test(e)); ok(!errs.length,'no console errors '+errs);
  await b.close(); console.log(bad?bad+' FAILED':'ALL OK'); process.exit(bad?1:0);
})().catch(e=>{ console.error(e); process.exit(1); });
````

- [ ] **Step 2: Run it and see it fail**

Run `python scripts/build_index.py`, then `node <tmp>/e2e.js <puppeteer-core folder> . <tmp>`. `puppeteer-core` comes with a global `@mermaid-js/mermaid-cli`; look under `npm root -g`.
Expected: an error, because `notePaths` is not defined.

- [ ] **Step 3: Apply these edits** (the CDN hashes were computed from the pinned files):

````diff
--- a/scripts/template/js/01_setup.js
+++ b/scripts/template/js/01_setup.js
@@ -4,15 +4,22 @@ const PAGES = [Object.assign({ch:-1}, DATA.top)];
 DATA.chapters.forEach((c,ci)=>c.docs.forEach((d,k)=>PAGES.push(Object.assign({ch:ci, no:(ci+1)+'.'+(k+1)}, d))));
 const byId = Object.fromEntries(PAGES.map((p,i)=>[p.id,i]));
 mermaid.initialize({startOnLoad:false, theme:'default', securityLevel:'loose'});
+// Notes are drawn with 'strict'. The setting is global, so drawing jobs run one after another.
+let mermaidQueue=Promise.resolve();
+function mermaidJob(securityLevel,fn){
+  const job=mermaidQueue.then(()=>{ mermaid.initialize({startOnLoad:false, theme:'default', securityLevel}); return fn(); });
+  mermaidQueue=job.catch(()=>{}); return job;
+}
 // Workaround: CommonMark fails to close **bold** next to Japanese punctuation such as ）」
-marked.use({extensions:[{name:'cjkStrong',level:'inline',
+const CJK_STRONG={extensions:[{name:'cjkStrong',level:'inline',
   start(src){ const i=src.indexOf('**'); return i<0?undefined:i; },
   tokenizer(src){
     const m=/^\*\*(?!\s)((?:\\.|`[^`]*`|[^*\\`]|\*(?!\*))+?)(?<!\s)\*\*(?!\*)/.exec(src);
     if(m) return {type:'cjkStrong', raw:m[0], tokens:this.lexer.inlineTokens(m[1])};
   },
   renderer(t){ return '<strong>'+this.parser.parseInline(t.tokens)+'</strong>'; }
-}]});
+}]};
+marked.use(CJK_STRONG);
 marked.use({renderer:{code(token){
   const text = typeof token==='object'?token.text:token;
   const lang = typeof token==='object'?token.lang:arguments[1];
--- a/scripts/template/js/04_nav.js
+++ b/scripts/template/js/04_nav.js
@@ -31,6 +31,7 @@ function markActive(){
     d.classList.toggle('cur', on);
     if(on) d.open = true;
   });
+  markNotes();
   const act = nav.querySelector('a.active');
   if(act && !terms.length) act.scrollIntoView({block:'nearest'});  // keep the result list where it is
 }
--- a/scripts/template/js/07_page.js
+++ b/scripts/template/js/07_page.js
@@ -8,6 +8,7 @@ async function show(i,sec){
   art.className = p.ch<0 ? 'toc' : '';
   if(p.ch<0) renderToc(art); else { art.innerHTML = marked.parse(p.md); numberHeadings(art,p); lastDoc=p.id; }
   buildOutline(art,p);
+  attachNotes(art,p);
   art.querySelectorAll('a[href]').forEach(a=>{
     const h=a.getAttribute('href');
     if(/^https?:/.test(h)){ a.target='_blank'; a.rel='noopener'; return; }
@@ -35,10 +36,10 @@ async function show(i,sec){
   markActive();
   scrollToSec(sec);
   document.getElementById('side').classList.remove('open'); scrim.classList.remove('show');
-  const nodes=art.querySelectorAll('.mermaid');
+  const nodes=[...art.querySelectorAll('.mermaid')].filter(n=>!n.closest('.note'));  // notes draw their own
   nodes.forEach(n=>{ n.textContent = n.textContent; n.id='m'+(mid++); });
-  try{ await mermaid.run({nodes}); }catch(e){ console.warn(e); }
-  art.querySelectorAll('img,.mermaid').forEach(n=>{ n.tabIndex=0; n.title='クリックで拡大'; });
+  try{ await mermaidJob('loose',()=>mermaid.run({nodes})); }catch(e){ console.warn(e); }
+  [...art.querySelectorAll('img'),...nodes].forEach(n=>{ n.tabIndex=0; n.title='クリックで拡大'; });
   if(sec==null) return;
   // Diagrams and images shift the layout, so scroll again after each, unless the reader has moved on
   const stay=()=>run===showRun && !userMoved;
--- a/scripts/template/js/20_main.js
+++ b/scripts/template/js/20_main.js
@@ -9,9 +9,9 @@ nav.addEventListener('click',e=>{  // clicking the current result again changes
 });
 document.getElementById('menu').addEventListener('click',()=>{ const o=document.getElementById('side').classList.toggle('open'); scrim.classList.toggle('show',o); });
 document.addEventListener('keydown',e=>{
-  if(e.target.tagName==='INPUT' || zoom.open) return;
+  if(e.target.closest?.('input,textarea,[contenteditable]') || document.querySelector('dialog[open]')) return;
   if(e.key==='ArrowRight' && cur<PAGES.length-1) location.hash=PAGES[cur+1].id;
   if(e.key==='ArrowLeft' && cur>0) location.hash=PAGES[cur-1].id || '';
 });
 window.addEventListener('hashchange',route);
-route(); buildNav();
+route(); buildNav(); drawNoteStatus(); notesSync.run();
--- a/scripts/template/page.html
+++ b/scripts/template/page.html
@@ -4,8 +4,8 @@
 <meta charset="utf-8">
 <meta name="viewport" content="width=device-width, initial-scale=1">
 <title>__TITLE__</title>
-<script src="https://cdn.jsdelivr.net/npm/marked@12/marked.min.js"></script>
-<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
+<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js" integrity="sha384-/TQbtLCAerC3jgaim+N78RZSDYV7ryeoBCVqTuzRrFec2akfBkHS7ACQ3PQhvMVi" crossorigin="anonymous"></script>
+<script src="https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js" integrity="sha384-EOXBFmc3gx5mb+vn0vPvvGqACToJD24hhacX5Yx+8NUUQrHIle/Qi5Bg9o3zKwW2" crossorigin="anonymous"></script>
 <style>
 __CSS__</style>
 </head>
@@ -14,6 +14,7 @@ __CSS__</style>
 <aside id="side">
   <h1><a href="#">__TITLE__</a></h1>
   <input id="q" type="search" placeholder="検索（タイトル・本文）">
+  <button id="nsync" type="button">ノート同期：<span class="st"></span></button>
   <nav id="nav"></nav>
 </aside>
 <main>
@@ -32,6 +33,19 @@ __CSS__</style>
   <div class="bar"><button type="button" data-z="out" aria-label="縮小">−</button><button type="button" data-z="in" aria-label="拡大">＋</button><button type="button" data-z="fit">全体</button><button type="button" data-z="close" aria-label="閉じる">✕</button></div>
   <div class="pic"></div>
 </dialog>
+<dialog id="nsdlg" aria-labelledby="nsttl">
+  <h2 id="nsttl">ノートの同期（GitHub Gist）</h2>
+  <p class="st" role="status"></p>
+  <p>GitHub のトークンを入力すると、この端末のノートを自分の Gist（リンクを知っている人だけが見られる secret gist）と同期します。</p>
+  <ul>
+    <li><a href="https://github.com/settings/tokens/new?scopes=gist&amp;description=aip-c01-notes" target="_blank" rel="noopener noreferrer">トークンを作成</a>（classic）：権限は <code>gist</code> だけにしてください。</li>
+    <li>トークンはこのブラウザーに保存されます。共用の端末では入力しないでください。</li>
+  </ul>
+  <form><input type="password" autocomplete="off" spellcheck="false" placeholder="ghp_..." aria-label="GitHub トークン">
+    <button type="submit">接続</button><button type="button" class="off">切断</button></form>
+  <p class="note-err" hidden></p>
+  <button type="button" class="close">閉じる</button>
+</dialog>
 <script id="data" type="application/json">__DATA__</script>
 <script>
 __JS__</script>
````

- [ ] **Step 4: Write `scripts/template/js/14_notes_ui.js`**

````js
// ---- Notes, UI: buttons and boxes under the headings, marks in the TOCs, the sync dialog ----
const noteStorage=(()=>{ try{ localStorage.getItem('x'); return localStorage; }catch(e){  // storage blocked by the browser
  return {length:0,key:()=>null,getItem:()=>null,removeItem(){},setItem(){ throw e; }}; } })();
const notes=createNotesStore(noteStorage);
// ==text== is a highlight. Not <mark>: the site search adds and removes those.
const NOTE_HL={extensions:[{name:'noteHl',level:'inline',
  start(src){ const i=src.indexOf('=='); return i<0?undefined:i; },
  tokenizer(src){ const m=/^==(?=[^\s=])([^\n]*?[^\s=])==(?!=)/.exec(src); if(m) return {type:'noteHl', raw:m[0], tokens:this.lexer.inlineTokens(m[1])}; },
  renderer(t){ return '<span class="hl">'+this.parser.parseInline(t.tokens)+'</span>'; }
}]};
const noteMd=new marked.Marked(CJK_STRONG,NOTE_HL,{gfm:true,breaks:true,renderer:NotesCore.noteRenderer});
let noteEdit=null;   // {doc, key} of the box being typed in
let noteBoxes=[];    // boxes on the current page
const notesSync=createNotesSync({store:notes,makeClient:t=>createGistClient(t),
  isEditing:(doc,path)=>!!noteEdit && noteEdit.doc===doc && noteEdit.key===NotesCore.keyOf(path),
  onStatus:()=>drawNoteStatus(), onChange:()=>refreshNotes()});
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
  view.innerHTML=noteMd.parse(body);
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
    btn.classList.toggle('has',!!raw); btn.title=label; btn.setAttribute('aria-label',label);
    el.hidden=!raw; el.dataset.tag=tag; el.classList.remove('edit'); el.replaceChildren();
    if(!raw) return;
    const head=make('div','note-head'), fold=make('button','note-fold'), sum=make('span','note-sum'), view=make('div','note-view','',{tabIndex:0,title:'クリックで編集'});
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
    head.append(fold,sum,make('span','note-state'),sel,edit,del);
    drawNote(view,body);
    view.addEventListener('click',e=>{ if(!e.target.closest('a,.mermaid') && !String(getSelection())) open(); });
    view.addEventListener('keydown',e=>{ if(e.key==='Enter' && e.target===view){ e.preventDefault(); open(); } });
    el.append(head,view); drawNoteState();
  }

  function open(){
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
  const s=notesSync.status.state, text=!notes.getMeta('token') ? '保存済み' : {ok:'同期済み',syncing:'同期中…',error:'保存済み・同期エラー'}[s]||'保存済み・同期待ち';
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
  const token=input.value.trim()||notes.getMeta('token'); if(!token) return;
  go.disabled=true; err.hidden=true;
  try{ await notesSync.connect(token); input.value=''; }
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
  const s=notesSync.status;
  nsync.querySelector('.st').textContent=s.state==='error'?'エラー ⚠':noteStatusText({state:s.state});
  nsync.classList.toggle('err',s.state==='error');
  nsdlg.querySelector('.st').textContent='状態：'+noteStatusText(s); nsdlg.classList.toggle('err',s.state==='error');
  nsdlg.querySelector('.off').hidden=!notes.getMeta('token');
}

// ---- When to sync, and changes made in another tab ----
document.addEventListener('visibilitychange',()=>notesSync.run());  // also when leaving: do not wait for the timer
window.addEventListener('online',()=>notesSync.run());
window.addEventListener('storage',e=>{
  if(e.key===null || e.key.startsWith(notes.DOC)) refreshNotes();
  else if(e.key===notes.PRE+'token') notesSync.run();
});
````

- [ ] **Step 5: Write `scripts/template/css/06_notes.css`**

````css
/* ---- Notes ---- */
.note-btn{margin-left:.4em;padding:2px 6px;border:none;border-radius:6px;background:none;font-size:14px;line-height:1.2;
  cursor:pointer;opacity:.35;filter:grayscale(1);vertical-align:middle;transition:opacity .15s}
@media (hover:hover){ .note-btn{opacity:0} .note-btn:not(.has){margin-right:-40px} :is(h1,h2,h3):hover>.note-btn{opacity:.6} }  /* touch screens always show it */
.note-btn.has{opacity:1;filter:none}
article .note-btn:hover,.note-btn:focus-visible{opacity:1;background:var(--accent-soft)}
.note{--tag:var(--accent);margin:8px 0 16px;border:1px solid var(--line);border-left:3px solid var(--tag);border-radius:0 8px 8px 0;
  background:var(--panel);font-size:14px;outline:none;container-type:inline-size}
.note[hidden],.note-view[hidden]{display:none}
.note[data-tag=important]{--tag:#d1242f}
.note[data-tag=review]{--tag:#b7791f}
.note[data-tag=done]{--tag:#1a7f4b}
.note.edit{border-color:var(--tag);box-shadow:0 2px 12px rgba(0,0,0,.08)}
.note-head{display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px;padding:4px 8px;font-size:12px;border-radius:0 7px 0 0;
  background:color-mix(in srgb,var(--tag) 9%,var(--panel))}
.note-head button,.note-tag{min-height:28px;padding:2px 8px;border:1px solid transparent;border-radius:6px;background:none;color:var(--muted);font:inherit;cursor:pointer}
.note-head button:hover,.note-tag:hover{border-color:var(--line);background:var(--panel);color:var(--ink)}
.note-head :focus-visible{outline:2px solid var(--accent);outline-offset:-1px}
.note-tag{color:var(--tag)}
.note-tag option{background:var(--panel);color:var(--ink)}
.note-head .note-fold{color:var(--tag);font-weight:600}
.note-sum{flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--ink);cursor:pointer}
.note:not(.folded) .note-sum{visibility:hidden}
.note-state{color:var(--muted);font-size:11px;white-space:nowrap}
.note-bar .note-state{margin-left:auto}
.hl,.note-head button.hl{background:#fde68a;color:#1f2328;border-radius:3px}
.note-view{padding:8px 14px;cursor:text;overflow-wrap:anywhere}
.note-view>:first-child{margin-top:0}
.note-view>:last-child{margin-bottom:0}
.note-view .mermaid{padding:8px}
.note textarea{display:block;width:100%;min-height:110px;padding:10px 14px;border:none;resize:none;overflow:hidden;outline:none;
  background:var(--panel);color:var(--ink);font:inherit;font-size:16px;line-height:1.6}  /* 16px: no zoom on iOS */
.note-prev{border-top:1px dashed var(--line);background:var(--bg);cursor:default}
@container (min-width:680px){  /* wide enough: text and preview side by side */
  .note-body:has(.note-prev:not([hidden])){display:grid;grid-template-columns:1fr 1fr}
  .note-prev{min-width:0;border-top:none;border-left:1px dashed var(--line)}
}
@container (max-width:479px){ .note-head{gap:2px;padding:4px} .note-head button,.note-tag{min-height:36px;padding:2px 7px} .note-tag{max-width:92px} }
.note-err{margin:6px 14px;color:var(--strong);font-size:13px}
a[data-note]::after{content:"📝";flex:none;margin-left:auto;font-size:11px;font-weight:700}
a[data-note=important]::after{content:"★";color:var(--strong)}
a[data-note=review]::after{content:"↻";color:#b7791f}
a[data-note=done]::after{content:"✓";color:#1a7f4b}
.toc-doc a[data-note]::after{margin-left:.4em}
#ntoast{position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom));z-index:60;transform:translateX(-50%);display:flex;align-items:center;gap:12px;
  padding:10px 16px;border-radius:10px;background:#1f2328;color:#fff;font-size:14px;white-space:nowrap;box-shadow:0 6px 20px rgba(0,0,0,.3)}
#ntoast button{border:none;background:none;color:#ffb077;font:inherit;font-weight:600;cursor:pointer}
@media (prefers-color-scheme: dark){
  .note[data-tag=important]{--tag:#ff7b72} .note[data-tag=review],a[data-note=review]::after{--tag:#e3b341;color:#e3b341}
  .note[data-tag=done],a[data-note=done]::after{--tag:#56d38a;color:#56d38a}
  .note[data-tag=review],.note[data-tag=done]{color:var(--ink)}
}
@media screen{ .note.folded .note-view{display:none} }
#nsync{display:block;width:100%;margin-bottom:10px;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:none;
  color:var(--muted);font:inherit;font-size:12px;text-align:left;cursor:pointer}
#nsync:hover{border-color:var(--accent);color:var(--ink)}
#nsync.err,#nsdlg.err .st{color:var(--strong)}
#nsdlg{width:min(480px,calc(100vw - 32px));padding:18px 20px;border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--ink);font-size:14px}
#nsdlg::backdrop{background:rgba(0,0,0,.4)}
#nsdlg h2{margin:0 0 8px;font-size:16px}
#nsdlg a{color:var(--accent)}
#nsdlg .st{font-weight:600}
#nsdlg form{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
#nsdlg input{flex:1;min-width:180px;padding:7px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);font:inherit;font-size:16px}
#nsdlg button{padding:6px 14px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);font:inherit;cursor:pointer}
#nsdlg button.close{display:block;margin-left:auto}
#nlost{margin-top:40px;padding-top:8px;border-top:1px solid var(--line)}
#nlost:empty{display:none}
.note-lost{color:var(--muted);font-size:13px}
.note-src{margin:10px 0 0;font-size:14px;font-weight:600}
@media print{ .note-btn,.note-head,.note:has(textarea),#nsdlg,#nsync,#ntoast{display:none!important} }
````

- [ ] **Step 6: Run both checks**

Run: `python scripts/build_index.py`, the `e2e.js` command from Step 2, and `node --test tests/notes.test.js`.
Expected: `18 chapters, 123 pages`; `ALL OK`; `pass 27`, `fail 0`.

- [ ] **Step 7: Look at the screenshots** `pc.png`, `dialog.png`, `table_diagram.png`, `paste.png`, `edit.png`, `folded.png`, `toast.png`, `phone_view.png`, `phone_edit.png`, `phone.png`, `phone_dialog.png` (light mode) and `dark.png`.

- [ ] **Step 8: Commit**

```bash
git add scripts/template
git commit -m "Add notes on pages and sections with gist sync" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
```

### Task 6: README and package check

**Files:**
- Modify: `README.md`, `.gitignore` (comment only)

- [ ] **Step 1: Add this section to `README.md`** before `## Writing rules`:

````markdown
## Notes

Point at a page title or heading and click 📝 to write a note (Markdown with live preview, saved as you type).
A note can be folded, deleted with undo, and marked 重要 / 要復習 / 理解済み; the mark also shows in the tables of contents.
The **＋ 表** and **＋ 図** buttons insert a table or a Mermaid diagram to edit, and
tables pasted from Excel, Word, Google Sheets or a web page are converted automatically. Notes are stored in the browser and are not part of this repository.

To sync between devices, press **ノート同期** in the sidebar on each device:

1. Create a [classic token](https://github.com/settings/tokens/new?scopes=gist&description=aip-c01-notes) with only the `gist` scope.
2. Paste it and press **接続**. The first device creates a secret gist; the others find it.

- The token is stored in the browser. Do not enter it on a shared device; revoke it on GitHub if a device is lost.
- A secret gist is unlisted, not private: anyone with its link can read it.
- Notes are attached to the file name and heading text. After a heading is renamed, its note moves
  to the end of the page. After a file is renamed, its notes stay in the gist but are not shown.
- If two devices edit the same note before syncing, both versions are kept in it.

Tests: `node --test tests/notes.test.js`
````

- [ ] **Step 2: Update the layout block in `README.md`**: add `tests/` with the text `notes.test.js      tests for the notes feature (Node, no dependencies)` after the `scripts/` entries. In `.gitignore`, extend the comment that lists committed files with `tests/ and docs/`.

- [ ] **Step 3: Build the deployed package**

Run: `python scripts/package_zip.py --lossless --out _dist --name site.zip`
Expected: it finishes without error; `index.html` in the zip contains `createNotesSync`, and the zip contains no `tests/` or `docs/` files. `_dist/` is ignored by git.

- [ ] **Step 4: Commit**

```bash
git add README.md .gitignore
git commit -m "Document section notes" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
```

- [ ] **Step 5: Hand over to the repo owner** for the one check that needs a real token: connect a PC and a phone, write a note on one, reopen the tab on the other.
