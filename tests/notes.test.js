// Run: node --test tests/notes.test.js
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const JS=path.join(__dirname,'..','scripts','template','js');
// The site files share one <script> scope, so load them the same way
const src=['10_notes_core.js','11_notes_store.js','12_notes_gist.js','13_notes_sync.js','13_notes_view.js'].filter(f=>fs.existsSync(path.join(JS,f)))
  .map(f=>fs.readFileSync(path.join(JS,f),'utf8')).join('\n');
const pick=n=>`${n}:typeof ${n}==='undefined'?undefined:${n}`;
const {NotesCore:C,createNotesStore,GistError,createGistClient,createNotesSync,createNotesViewer}=
  new Function(src+`;return {${['NotesCore','createNotesStore','GistError','createGistClient','createNotesSync','createNotesViewer'].map(pick)}}`)();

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

// ---- read-only link ----
function viewer(g,opt={}){
  const st=memory(), own=createNotesStore(st), store=createNotesStore(st,undefined,'aipc01.view.');
  return {own,store,view:createNotesViewer({store,client:createGistClient(null,g.fetch),...opt})};
}
test('viewId: only a well-formed link',()=>{
  assert.equal(C.viewId('#view=0a1B'),'0a1B');
  for(const h of ['','#','#view=','#view=a/b','#view=a?x','#01_a/01_x.md']) assert.equal(C.viewId(h),null);
});
test('view: shows and follows the notes without a token, apart from the own notes',async()=>{
  const g=github(), a=device(g); a.store.setText(D,['A'],'one'); a.store.setText(E,[],'gone'); await a.sync.connect('t');
  const v=viewer(g), n=g.log.length; v.own.setText(D,['A'],'mine'); await v.view.open('g1');
  assert.equal(v.store.get(D,['A']),'one'); assert.equal(v.own.get(D,['A']),'mine'); assert.deepEqual(v.own.docs(),[D]);
  a.store.setText(D,['A'],'two'); a.store.setText(E,[],''); await a.sync.run(); const m=g.log.length; await v.view.run();
  assert.equal(v.store.get(D,['A']),'two'); assert.deepEqual(v.store.docs(),[D]); assert.equal(v.view.status.state,'ok');
  [g.log[n],...g.log.slice(m)].forEach(r=>{ assert.equal(r.method,'GET'); assert.ok(!('Authorization' in r.headers)); });
  v.view.close(); assert.deepEqual(v.store.docs(),[]); assert.equal(v.store.getMeta('gistId'),null); assert.equal(v.own.get(D,['A']),'mine');
});
test('view: offline keeps the copy, a deleted or foreign gist clears it',async()=>{
  const g=github(), a=device(g); a.store.setText(D,[],'x'); await a.sync.connect('t');
  const v=viewer(g); await v.view.open('g1');
  g.fail='offline'; await v.view.run(); assert.equal(v.store.get(D,[]),'x'); assert.equal(v.view.status.state,'pending');
  g.fail=null; g.gists=[]; await v.view.run(); assert.equal(v.view.status.kind,'missing'); assert.deepEqual(v.store.docs(),[]);
  g.add({'x.txt':{content:'x'}}); await v.view.open('g1'); assert.equal(v.view.status.kind,'missing');
});
test('view: refresh is limited, and the rate limit is waited for',async()=>{
  const g=github(); let t=0; g.add(META); const v=viewer(g,{now:()=>t}); await v.view.open('g1');
  await v.view.refresh(); assert.equal(g.log.length,1); t=60000; await v.view.refresh(); assert.equal(g.log.length,2);
  g.fail={status:403,headers:{'x-ratelimit-remaining':'0','x-ratelimit-reset':'100'}}; await v.view.run(); g.fail=null;
  await v.view.run(); assert.equal(g.log.length,3); t=101000; await v.view.run(); assert.equal(v.view.status.state,'ok');
});
test('view: another link opened while the first is loading wins',async()=>{
  const g=github(), f=x=>({...META,[C.fileName(D)]:{content:C.encodeFile(D,[{path:[],text:x,updatedAt:'1'}])}});
  g.add(f('first')); g.add(f('second')); const v=viewer(g); v.view.open('g1'); await v.view.open('g2');
  assert.equal(v.store.get(D,[]),'second'); assert.equal(v.view.status.state,'ok');
});
