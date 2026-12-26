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
