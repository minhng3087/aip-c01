// ---- Search: shared by the sidebar box (title + body) and the filter on the global TOC ----
// Words treated as the same term. The notes often use only one of the spellings.
const SYN=[['ガードレール','guardrail'],['ファインチューニング','fine-tuning'],['エンベディング','埋め込み','embedding'],
  ['ナレッジベース','knowledge base'],['ベクターストア','ベクトルストア','vector store'],['ベクター','ベクトル','vector'],
  ['リランカー','リランク','re-rank','rerank'],['ハルシネーション','幻覚','hallucination'],['レイテンシ','latency'],
  ['チャンキング','チャンク','chunking','chunk'],['エージェント','agent'],['プロンプト','prompt'],['トークン','token'],
  ['オーケストレーション','orchestration'],['検索拡張生成','rag'],['ベッドロック','bedrock'],['セージメーカー','sagemaker'],['ラムダ','lambda']];
// Fold width, case and hiragana/katakana. Keeps a map from folded positions back to the original text.
function fold(text){
  const m=[]; let n='', at=0;
  for(const c of text.match(/[\uFF66-\uFF9D][\uFF9E\uFF9F]?|[\s\S]/gu)||[]){
    const x=(c<'\x80' ? c : c.normalize('NFKC')).toLowerCase().replace(/[\u3041-\u3096]/g,h=>String.fromCharCode(h.charCodeAt(0)+0x60));
    for(let j=0;j<x.length;j++) m.push(at);
    n+=x; at+=c.length;
  }
  m.push(at);
  return {text,n,m};
}
// A query is a list of terms (all required); a term is a list of accepted spellings
function parseQuery(q){
  return [...new Set(fold(q).n.split(/\s+/).filter(Boolean))].map(t=>{
    const latin=/^[\x00-\x7f]/.test(t), base=latin ? t.replace(/s$/,'') : t;
    const same=SYN.filter(g=>g.some(w=>w===base || (!latin && t.length>=3 && w.startsWith(t))));
    return [...new Set([t,...same.flat()])];
  });
}
// Latin words match only from the start of a word, so "RAG" does not hit "storage" (but does hit "GraphRAG")
function wordStart(N,i){
  if(!i || !/[a-z0-9]/.test(N.n[i-1])) return true;
  const o=N.text, a=N.m[i];
  return /[A-Z]/.test(o[a]) && (/[a-z0-9]/.test(o[a-1]) || /[a-z]/.test(o[a+1]||''));
}
function findTerm(N,term,max=Infinity){
  const out=[];
  for(const w of term) for(let i=N.n.indexOf(w); i>=0 && out.length<max; i=N.n.indexOf(w,i+w.length))
    if(!/[a-z0-9]/.test(w[0]) || wordStart(N,i)) out.push([N.m[i],N.m[i+w.length-1]+1]);
  return out;
}
const has=(N,term)=>findTerm(N,term,1).length>0;
function ranges(N,terms){  // merged, sorted
  const r=terms.flatMap(t=>findTerm(N,t)).sort((a,b)=>a[0]-b[0]), out=[];
  r.forEach(([a,b])=>{ const l=out[out.length-1]; if(l && a<=l[1]) l[1]=Math.max(l[1],b); else out.push([a,b]); });
  return out;
}
function markedText(N,terms,from=0,to=N.text.length){  // fragment of N.text[from,to) with the hits marked
  const f=document.createDocumentFragment(); let at=from;
  ranges(N,terms).forEach(([a,b])=>{
    if(a<at || b>to) return;
    const m=document.createElement('mark'); m.textContent=N.text.slice(a,b);
    f.append(N.text.slice(at,a),m); at=b;
  });
  f.append(N.text.slice(at,to));
  return f;
}
function unmark(root){ root.querySelectorAll('mark').forEach(m=>{ const p=m.parentNode; m.replaceWith(...m.childNodes); p.normalize(); }); }
function markIn(root,terms){
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT), ns=[];
  while(w.nextNode()) if(!w.currentNode.parentElement.closest('.mermaid,.hn')) ns.push(w.currentNode);
  ns.forEach(n=>{ const N=fold(n.data); if(terms.some(t=>has(N,t))) n.replaceWith(markedText(N,terms)); });
}
