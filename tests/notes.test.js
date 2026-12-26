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
