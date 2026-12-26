const DATA = JSON.parse(document.getElementById('data').textContent);
// Flatten all pages into one list (global TOC, then each chapter's files)
const PAGES = [Object.assign({ch:-1}, DATA.top)];
DATA.chapters.forEach((c,ci)=>c.docs.forEach((d,k)=>PAGES.push(Object.assign({ch:ci, no:(ci+1)+'.'+(k+1)}, d))));
const byId = Object.fromEntries(PAGES.map((p,i)=>[p.id,i]));
mermaid.initialize({startOnLoad:false, theme:'default', securityLevel:'loose'});
// Notes are drawn with 'strict'. The setting is global, so drawing jobs run one after another.
let mermaidQueue=Promise.resolve();
function mermaidJob(securityLevel,fn){
  const job=mermaidQueue.then(()=>{ mermaid.initialize({startOnLoad:false, theme:'default', securityLevel}); return fn(); });
  mermaidQueue=job.catch(()=>{}); return job;
}
// Workaround: CommonMark fails to close **bold** next to Japanese punctuation such as ）」
const CJK_STRONG={extensions:[{name:'cjkStrong',level:'inline',
  start(src){ const i=src.indexOf('**'); return i<0?undefined:i; },
  tokenizer(src){
    const m=/^\*\*(?!\s)((?:\\.|`[^`]*`|[^*\\`]|\*(?!\*))+?)(?<!\s)\*\*(?!\*)/.exec(src);
    if(m) return {type:'cjkStrong', raw:m[0], tokens:this.lexer.inlineTokens(m[1])};
  },
  renderer(t){ return '<strong>'+this.parser.parseInline(t.tokens)+'</strong>'; }
}]};
marked.use(CJK_STRONG);
marked.use({renderer:{code(token){
  const text = typeof token==='object'?token.text:token;
  const lang = typeof token==='object'?token.lang:arguments[1];
  if(lang==='mermaid') return '<div class="mermaid">'+text.replace(/</g,'&lt;')+'</div>';
  return false;
}}});
const nav = document.getElementById('nav');
let cur = 0;
