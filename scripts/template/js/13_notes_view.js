// ---- Notes, read-only copy of a gist opened through a link (#view=<gist id>). No token, never writes to GitHub ----
// The copy has its own store, so the notes of this device are not touched. status is as in createNotesSync.
function createNotesViewer({store,client,onStatus=()=>{},onChange=()=>{},now=()=>Date.now(),minGap=60000}){
  const {META_FILE,fileName,readFiles}=NotesCore;
  let running=null, again=false, last=-Infinity, retryAt=0, status={state:'off'};
  const setStatus=s=>{ status=s; onStatus(s); }, clear=()=>store.docs().forEach(d=>store.update(d,()=>[]));
  async function once(){
    const id=store.getMeta('gistId');
    if(!id){ setStatus({state:'off'}); return; }
    if(now()<retryAt){ setStatus({state:'pending',kind:'rate',retryAt}); return; }
    last=now(); setStatus({state:'syncing'});
    try{
      const gist=await client.get(id);
      if(store.getMeta('gistId')!==id) return;
      if(!(META_FILE in gist.files)) throw new GistError('missing');  // not a gist made by this site
      if(gist.updated_at>=(store.getMeta('remoteAt')||'')){  // a lagging replica may answer with an older version
        const {docs,bad}=readFiles(gist.files);
        if(gist.truncated){ setStatus({state:'error',kind:'broken',bad}); return; }
        let changed=false;
        new Set([...store.docs(),...docs.keys()]).forEach(doc=>{
          if(bad.includes(fileName(doc))) return;
          const list=(docs.get(doc)||[]).map(({path,text,updatedAt})=>({path,text,base:'',updatedAt}));
          if(store.update(doc,()=>list)) changed=true;
        });
        store.setMeta('remoteAt',gist.updated_at);
        if(changed) onChange();
        if(bad.length){ setStatus({state:'error',kind:'broken',bad}); return; }
      }
      store.setMeta('lastSync',new Date(now()).toISOString()); setStatus({state:'ok'});
    }catch(e){
      if(store.getMeta('gistId')!==id) return;
      if(!(e instanceof GistError)){ console.error(e); setStatus({state:'error',kind:'local'}); return; }
      if(e.kind==='rate') retryAt=e.retryAt;
      if(e.kind==='missing'){ clear(); onChange(); }  // deleting the gist is how its owner stops sharing
      setStatus({state:e.kind==='network'||e.kind==='rate'?'pending':'error',kind:e.kind});
    }
  }
  function run(){
    if(running){ again=true; return running; }
    running=(async()=>{ do{ again=false; await once(); }while(again); running=null; })();
    return running;
  }
  return {
    run,
    refresh(){ if(now()-last>=minGap) return run(); },  // for frequent events: stays within the limit of GitHub
    open(id){ if(id!==store.getMeta('gistId')){ store.setMeta('gistId',id); store.setMeta('remoteAt',null); store.setMeta('lastSync',null); clear(); } return run(); },
    close(){ store.setMeta('gistId',null); store.setMeta('remoteAt',null); clear(); setStatus({state:'off'}); },
    get status(){ return status; }
  };
}
