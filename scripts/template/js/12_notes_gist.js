// ---- Notes, GitHub Gist client. The token is only ever sent in a header to api.github.com.
// Without a token the client can only get() a gist whose id is known (60 requests an hour per IP address). ----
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
        headers:{...(token?{Authorization:'Bearer '+token}:{}),Accept:'application/vnd.github+json',...(body?{'Content-Type':'application/json'}:{})},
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
