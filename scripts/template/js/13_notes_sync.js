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
