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
  // files of a gist -> notes per page, and the names of the files that cannot be read
  function readFiles(files){
    const docs=new Map(), bad=[];
    Object.entries(files).forEach(([name,f])=>{
      if(name===META_FILE) return;
      try{ if(f.truncated) throw new Error('truncated'); const d=decodeFile(name,f.content); docs.set(d.doc,d.notes); }
      catch(e){ bad.push(name); }
    });
    return {docs,bad};
  }
  const viewId=hash=>(/^#view=([0-9a-z]{1,64})$/i.exec(hash)||[])[1]||null;  // gist id in a read-only link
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
  return {META_FILE,SEP,keyOf,headingPaths,splitTag,joinTag,merge,fileName,encodeFile,decodeFile,readFiles,viewId,tableText,tsvRows,safeDiagram,noteRenderer};
})();
