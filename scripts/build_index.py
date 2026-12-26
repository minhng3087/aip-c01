"""Build index.html (at the project root) that bundles the Markdown of every chapter.

Usage: python scripts/build_index.py
- The project root is the folder above scripts/ (or the script's own folder if it is not in scripts/).
- A folder containing 00_index.md is a "chapter". Chapters are ordered by the start page in the
  "出典" (source) line of 00_index.md.
- 00_index.md itself is not shown on the site. A single global TOC lists chapter -> file -> ## -> ###
  with sequential numbering.
- Markdown is embedded in the HTML, so index.html plus each chapter's images/ folder is all you need
  (marked / mermaid are loaded from a CDN, so an internet connection is required).
- Re-run this script after adding or editing a chapter.
"""
import json
import re
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parent if _HERE.name == "scripts" else _HERE
OUT = ROOT / "index.html"
SITE_TITLE = "AWS Certified Generative AI Developer（AIP-C01）まとめ"


def chapter_start(index_md: str) -> int:
    m = re.search(r"p\.(\d+)", index_md)
    return int(m.group(1)) if m else 10**9


def title_of(md: str, fallback: str) -> str:
    m = re.search(r"^# (.+)$", md, re.M)
    return m.group(1).strip() if m else fallback


HEAD_RE = re.compile(r"^(#{2,3}) +(.+?)\s*#*\s*$")


def headings(md: str):
    """Return ## and ### headings in order (skipping code blocks); must match the order of rendered h2/h3."""
    out, fence = [], False
    for line in md.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            continue
        m = None if fence else HEAD_RE.match(line)
        if m:
            out.append((len(m.group(1)), m.group(2)))
    return out



def collect():
    chapters = []
    for d in (p for p in ROOT.iterdir() if p.is_dir() and (p / "00_index.md").exists()):
        idx = (d / "00_index.md").read_text(encoding="utf-8")
        m = re.search(r"出典：.*?(p\.[\d–\-]+)", idx)
        docs = []
        # 00_index.md (chapter TOC) is not published; there is only one global TOC
        for f in sorted(d.glob("[0-9][0-9]_*.md")):
            if f.name.startswith("00_"):
                continue
            md = f.read_text(encoding="utf-8")
            # Rewrite image paths relative to index.html (project root)
            md = md.replace("](images/", f"]({d.name}/images/")
            docs.append({"id": f"{d.name}/{f.name}", "title": title_of(md, f.stem), "md": md})
        chapters.append({"dir": d.name, "name": title_of(idx, d.name).split("：")[0],
                         "start": chapter_start(idx), "pages": m.group(1) if m else "", "docs": docs})
    chapters.sort(key=lambda c: c["start"])
    return chapters


def top_page(chapters):
    """Global TOC data: chapter -> file -> ## / ### headings. Numbering, folding and filtering are done in JS.
    Heading links are "<file id>:<index>" (index = 0-based position of the h2/h3 within that file)."""
    toc = [{"name": c["name"], "pages": c["pages"],
            "docs": [{"id": d["id"], "title": d["title"], "heads": headings(d["md"])} for d in c["docs"]]}
           for c in chapters]
    return {"id": "", "title": "全体目次", "md": "", "toc": toc}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<script src="https://cdn.jsdelivr.net/npm/marked@12/marked.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<style>
:root{
  --bg:#f7f7f5; --panel:#ffffff; --ink:#1f2328; --muted:#646a73; --line:#e3e3df;
  --accent:#c2550a; --accent-soft:#fdf0e6; --code:#f2f2ef; --side:#fbfbfa; --strong:#d1242f;
  --h2:#1d4ed8; --h2-bg:#eaf1fe; --h3:#0f766e; --h4:#7c3aed;
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#16181c; --panel:#1d2025; --ink:#e6e6e3; --muted:#9aa0a8; --line:#2e3238;
    --accent:#ff9a4d; --accent-soft:#2c2219; --code:#25282e; --side:#1a1c20; --strong:#ff7b72;
    --h2:#8ab4ff; --h2-bg:#1b2638; --h3:#5eead4; --h4:#c4b5fd; }
}
*{box-sizing:border-box}
html,body{margin:0}
body{min-height:100vh}  /* with height:100% the body is only one screen tall and the sticky sidebars scroll away */
body{font-family:"Hiragino Sans","Noto Sans JP","Yu Gothic UI","Meiryo",system-ui,sans-serif;
  background:var(--bg);color:var(--ink);font-size:15px;line-height:1.75;display:flex}
aside{width:340px;flex:none;height:100vh;position:sticky;top:0;overflow-y:auto;
  background:var(--side);border-right:1px solid var(--line);padding:20px 14px 40px}
aside h1{font-size:15px;margin:0 6px 14px;line-height:1.4}
aside h1 a{color:inherit;text-decoration:none}
#q{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:6px;
  background:var(--panel);color:var(--ink);font:inherit;font-size:13px;margin-bottom:10px}
details{margin:2px 0}
summary{cursor:pointer;padding:7px 8px;border-radius:6px;font-size:13px;font-weight:600;line-height:1.45;list-style:none;display:flex;gap:8px}
summary::-webkit-details-marker{display:none}
summary::before{content:"▸";color:var(--muted);flex:none;transition:transform .15s}
details[open]>summary::before{transform:rotate(90deg)}
summary:hover{background:var(--accent-soft)}
summary .cnt{margin-left:auto;color:var(--muted);font-weight:400;font-size:12px}
details.cur>summary{color:var(--accent)}
nav a{display:flex;gap:10px;padding:5px 8px 5px 26px;border-radius:6px;color:var(--ink);
  text-decoration:none;font-size:13px;line-height:1.45}
nav a.home{padding-left:8px;font-weight:600}
nav a:hover{background:var(--accent-soft)}
nav a.active{background:var(--accent-soft);color:var(--accent);font-weight:600}
nav .num{flex:none;width:30px;color:var(--muted);font-variant-numeric:tabular-nums}
nav a.active .num{color:var(--accent)}
/* ---- Search results in the sidebar ---- */
.sr-info{margin:4px 8px 8px;font-size:12px;color:var(--muted)}
.sr{padding:6px 0;border-top:1px solid var(--line)}
.sr>a{padding-left:8px;font-weight:600}
.sr a.sec{display:block;padding:4px 8px 4px 20px;font-size:12.5px}
.sr a.sec .num{margin-right:.5em}
.sr a.sec small{display:block;color:var(--muted);font-size:12px;line-height:1.5;overflow-wrap:anywhere}
.sr summary{padding:3px 8px 3px 20px;font-size:12px;font-weight:400;color:var(--muted)}
main{flex:1;min-width:0;padding:40px 48px 80px}
.crumb{max-width:880px;margin:0 auto 10px;font-size:12px;color:var(--muted)}
.crumb a{color:var(--muted)}
article{max-width:880px;margin:0 auto;background:var(--panel);border:1px solid var(--line);
  border-radius:10px;padding:40px 48px}
article h1{font-size:26px;line-height:1.35;margin:0 0 16px;padding-bottom:12px;border-bottom:2px solid var(--accent)}
article h2{font-size:20px;margin:40px 0 12px;padding:6px 12px;color:var(--h2);background:var(--h2-bg);
  border-left:5px solid var(--h2);border-radius:0 6px 6px 0}
article h3{font-size:17px;margin:28px 0 8px;color:var(--h3);padding-bottom:3px;border-bottom:1px dashed var(--h3)}
article h4{font-size:15px;margin:22px 0 6px;color:var(--h4)}
article h2,article h3{scroll-margin-top:16px}
article .hn{margin-right:.5em;font-variant-numeric:tabular-nums}
article.toc a{text-decoration:none}
article.toc strong{color:inherit}
.toc-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:8px 0 20px}
.toc-cards a{display:flex;flex-direction:column;gap:2px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;
  color:var(--ink);background:var(--panel);transition:border-color .15s,transform .15s}
.toc-cards a:hover{border-color:var(--h2);transform:translateY(-1px)}
.toc-cards b{font-size:22px;line-height:1;color:var(--h2)}
.toc-cards span{font-size:13px;font-weight:600;line-height:1.4}
.toc-cards small{font-size:11px;color:var(--muted)}
.toc-bar{position:sticky;top:0;z-index:2;display:flex;gap:8px;align-items:center;flex-wrap:wrap;
  padding:10px 0;margin-bottom:4px;background:var(--panel);border-bottom:1px solid var(--line)}
.toc-bar input{flex:1;min-width:180px;padding:7px 10px;border:1px solid var(--line);border-radius:6px;
  background:var(--bg);color:var(--ink);font:inherit;font-size:13px}
.toc-bar button{padding:6px 12px;border:1px solid var(--line);border-radius:6px;background:var(--panel);
  color:var(--ink);font:inherit;font-size:12px;cursor:pointer}
.toc-bar button:hover{border-color:var(--h2);color:var(--h2)}
.toc-bar .hit{font-size:12px;color:var(--muted)}
.toc-ch{scroll-margin-top:64px}
.toc-ch>h2{margin-top:28px}
.toc-ch>h2 small{font-size:12px;font-weight:400;color:var(--muted);margin-left:8px}
.toc-doc{border:1px solid var(--line);border-radius:8px;margin:6px 0;background:var(--panel)}
.toc-doc[open]{border-color:var(--h2)}
.toc-doc.last{box-shadow:inset 3px 0 0 var(--accent)}
.toc-doc>summary{font-size:14px;padding:9px 12px;align-items:baseline}
.toc-doc>summary:hover{background:var(--h2-bg)}
.toc-doc>summary a{color:var(--ink);font-weight:600}
.toc-doc>summary a:hover{color:var(--h2);text-decoration:underline}
.toc-doc>summary .cnt{font-size:11px;white-space:nowrap}
.toc-h2{list-style:none;margin:0;padding:2px 14px 10px 34px}
.toc-h2>li{padding:5px 0;border-top:1px dashed var(--line)}
.toc-h2>li:first-child{border-top:none}
.toc-h2>li>a{color:var(--h2);font-size:14px;font-weight:600}
.toc-h3{display:flex;flex-wrap:wrap;gap:4px 6px;margin-top:4px}
.toc-h3 a{font-size:12px;line-height:1.5;padding:1px 8px;border:1px solid var(--line);border-radius:999px;color:var(--h3)}
.toc-h3 a:hover,.toc-h2>li>a:hover{background:var(--h2-bg)}
.toc-h3 .hn{margin-right:.35em;color:var(--muted)}
mark{background:#fde68a;color:inherit;border-radius:2px}
@media (prefers-color-scheme: dark){ mark{background:#6b5310} }
article a{color:var(--accent);overflow-wrap:break-word}
article strong{color:var(--strong)}
article img{display:block;max-width:100%;height:auto;margin:12px 0;border:1px solid var(--line);border-radius:8px;background:#fff}
blockquote{margin:12px 0;padding:6px 14px;border-left:3px solid var(--line);color:var(--muted);font-size:13px}
blockquote p{margin:4px 0}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:14px;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:7px 11px;text-align:left;vertical-align:top}
th{background:var(--code);white-space:nowrap}
code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:.9em;
  font-family:ui-monospace,"Cascadia Code",Consolas,monospace}
pre{background:var(--code);padding:14px;border-radius:8px;overflow-x:auto}
pre code{background:none;padding:0}
.mermaid{background:#fff;border:1px solid var(--line);border-radius:8px;padding:16px;
  margin:16px 0;text-align:center;overflow-x:auto}
ul,ol{padding-left:1.5em}
li{margin:2px 0}
.pager{display:flex;justify-content:space-between;gap:12px;max-width:880px;margin:20px auto 0}
.pager a{flex:1;padding:12px 16px;border:1px solid var(--line);border-radius:8px;background:var(--panel);
  color:var(--ink);text-decoration:none;font-size:13px}
.pager a:hover{border-color:var(--accent)}
.pager a small{display:block;color:var(--muted)}
.pager .next{text-align:right}
/* ---- On-page TOC (desktop: fixed right column / phone & tablet: bottom sheet) ---- */
#prog{position:fixed;top:0;left:0;right:0;height:3px;z-index:30;pointer-events:none}
#prog i{display:block;height:100%;width:0;background:var(--accent);transition:width .1s linear}
.otl{width:272px;flex:none;height:100vh;position:sticky;top:0;overflow-y:auto;padding:44px 20px 40px 4px;
  font-size:13px;scrollbar-width:thin;overscroll-behavior:contain}
.otl[hidden]{display:none!important}
.otl .ttl{display:flex;align-items:center;justify-content:space-between;margin:0 0 10px 14px;
  font-size:11px;font-weight:700;color:var(--muted);letter-spacing:.08em}
.otl .ttl button{display:none}
.otl .list{border-left:1px solid var(--line)}
.otl a{position:relative;display:flex;gap:8px;padding:5px 8px 5px 14px;margin-left:-1px;border-left:2px solid transparent;
  color:var(--muted);text-decoration:none;line-height:1.5;border-radius:0 6px 6px 0;transition:color .15s,background .15s}
.otl a:hover{color:var(--ink);background:var(--code)}
.otl .grp>a{font-weight:500}
.otl .grp.cur>a{color:var(--ink);font-weight:700}
.otl .subs{display:none;padding:0 0 4px}
.otl .grp.cur .subs{display:block}
.otl .subs a{padding-left:26px;font-size:12.5px}
.otl a.on{color:var(--accent)!important;border-left-color:var(--accent);background:var(--accent-soft)}
.otl .hn{flex:none;font-size:11.5px;font-variant-numeric:tabular-nums;opacity:.75;padding-top:1px}
#topbar{display:none}
#totop{position:fixed;right:20px;bottom:20px;z-index:20;width:42px;height:42px;border-radius:50%;
  border:1px solid var(--line);background:var(--panel);color:var(--ink);font-size:18px;cursor:pointer;
  box-shadow:0 4px 14px rgba(0,0,0,.12);opacity:0;transform:translateY(10px);pointer-events:none;transition:opacity .2s,transform .2s}
#totop.show{opacity:1;transform:none;pointer-events:auto}
#totop:hover{color:var(--accent);border-color:var(--accent)}
#scrim{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.4);opacity:0;pointer-events:none;transition:opacity .2s}
#scrim.show{opacity:1;pointer-events:auto}
/* Below 1200px: replace the right column with a top bar + bottom sheet */
@media (max-width:1199px){
  main{padding-top:0}
  #topbar{display:flex;align-items:center;gap:8px;position:sticky;top:0;z-index:25;height:52px;
    margin:0 -48px 18px;padding:0 16px;background:color-mix(in srgb,var(--bg) 88%,transparent);
    backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
  #here{flex:1;min-width:0;display:flex;align-items:center;gap:8px;height:36px;padding:0 12px;border:1px solid var(--line);
    border-radius:999px;background:var(--panel);color:var(--ink);font:inherit;font-size:13px;cursor:pointer;text-align:left}
  #here .t{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  #here .t b{color:var(--accent);font-weight:600;margin-right:6px;font-variant-numeric:tabular-nums}
  #here .chev{flex:none;color:var(--muted);font-size:11px}
  #here:disabled{cursor:default}
  #here:disabled .chev{display:none}
  .otl{position:fixed;left:0;right:0;bottom:0;top:auto;z-index:50;width:auto;max-width:640px;height:auto;max-height:72vh;
    margin:0 auto;padding:0 12px calc(16px + env(safe-area-inset-bottom));background:var(--panel);
    border-radius:16px 16px 0 0;box-shadow:0 -8px 30px rgba(0,0,0,.22);transform:translateY(105%);transition:transform .25s ease}
  .otl.open{transform:none}
  .otl::before{content:"";display:block;width:40px;height:4px;border-radius:2px;background:var(--line);margin:10px auto 4px}
  .otl .ttl{position:sticky;top:0;z-index:1;margin:0 -12px 6px;padding:8px 16px 10px 26px;background:var(--panel);
    border-bottom:1px solid var(--line);font-size:13px;letter-spacing:0;color:var(--ink)}
  .otl .ttl button{display:block;width:32px;height:32px;border:none;border-radius:50%;background:var(--code);color:var(--ink);font-size:14px;cursor:pointer}
  .otl a{padding:9px 10px 9px 14px;font-size:14px}
  .otl .subs a{padding-left:28px;font-size:13px}
  .otl .grp .subs{display:block}
  #totop{bottom:calc(20px + env(safe-area-inset-bottom))}
}
#menu{display:none}
@media (max-width:860px){
  body{display:block}
  aside{position:fixed;left:0;top:0;z-index:50;width:min(340px,86vw);transform:translateX(-100%);transition:transform .25s ease;box-shadow:0 0 24px rgba(0,0,0,.2)}
  aside.open{transform:none}
  main{padding:0 0 40px}
  #topbar{margin:0 0 4px;padding:0 10px}
  #menu{display:flex;align-items:center;justify-content:center;flex:none;width:36px;height:36px;border:1px solid var(--line);
    border-radius:50%;background:var(--panel);color:var(--ink);font-size:16px;cursor:pointer}
  .crumb{padding:6px 16px 0;margin-bottom:6px}
  article{border:none;border-radius:0;padding:12px 16px 28px;font-size:15.5px}
  article h1{font-size:22px}
  article h2{font-size:18px;margin-top:32px}
  article h3{font-size:16px}
  article h2,article h3{scroll-margin-top:64px}
  .pager{padding:0 12px;flex-direction:column}
  .pager .next{text-align:left}
  th,td{padding:6px 8px;font-size:13px}
  #totop{right:14px;width:44px;height:44px}
}
/* ---- Zoom viewer for images and diagrams ---- */
article img,.mermaid:has(svg){cursor:zoom-in}
article img:hover,.mermaid:has(svg):hover{border-color:var(--accent)}
article img:focus-visible,.mermaid:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#zoom{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:none;
  overflow:hidden;background:rgba(0,0,0,.82);touch-action:none;user-select:none;-webkit-user-select:none}
#zoom::backdrop{background:none}
#zoom .pic{position:absolute;left:0;top:0;background:#fff;border-radius:6px;cursor:zoom-in}
#zoom.in .pic{cursor:grab}
#zoom.drag .pic{cursor:grabbing}
#zoom .pic>*{display:block;width:100%!important;height:100%!important;max-width:none!important;pointer-events:none}
#zoom .bar{position:absolute;right:14px;top:14px;z-index:1;display:flex;gap:8px}
#zoom .bar button{min-width:42px;height:42px;padding:0 12px;border:1px solid rgba(255,255,255,.35);border-radius:21px;
  background:rgba(30,30,30,.85);color:#fff;font:inherit;font-size:16px;cursor:pointer}
#zoom .bar button:hover{border-color:#fff}
@media print{ aside,#menu,.pager,.crumb,.otl,#topbar,#totop,#prog,#scrim{display:none!important} main{padding:0} article{border:none} }
</style>
</head>
<body>
<div id="prog"><i></i></div>
<aside id="side">
  <h1><a href="#">__TITLE__</a></h1>
  <input id="q" type="search" placeholder="検索（タイトル・本文）">
  <nav id="nav"></nav>
</aside>
<main>
  <header id="topbar">
    <button id="menu" type="button" aria-label="全体の目次">☰</button>
    <button id="here" type="button" aria-label="このページの目次"><span class="t"></span><span class="chev">目次 ▾</span></button>
  </header>
  <div class="crumb" id="crumb"></div>
  <article id="doc"></article>
  <div class="pager" id="pager"></div>
</main>
<nav class="otl" id="otl" hidden></nav>
<div id="scrim"></div>
<button id="totop" type="button" aria-label="ページの先頭へ">↑</button>
<dialog id="zoom" aria-label="拡大表示">
  <div class="bar"><button type="button" data-z="out" aria-label="縮小">−</button><button type="button" data-z="in" aria-label="拡大">＋</button><button type="button" data-z="fit">全体</button><button type="button" data-z="close" aria-label="閉じる">✕</button></div>
  <div class="pic"></div>
</dialog>
<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById('data').textContent);
// Flatten all pages into one list (global TOC, then each chapter's files)
const PAGES = [Object.assign({ch:-1}, DATA.top)];
DATA.chapters.forEach((c,ci)=>c.docs.forEach((d,k)=>PAGES.push(Object.assign({ch:ci, no:(ci+1)+'.'+(k+1)}, d))));
const byId = Object.fromEntries(PAGES.map((p,i)=>[p.id,i]));
mermaid.initialize({startOnLoad:false, theme:'default', securityLevel:'loose'});
// Workaround: CommonMark fails to close **bold** next to Japanese punctuation such as ）」
marked.use({extensions:[{name:'cjkStrong',level:'inline',
  start(src){ const i=src.indexOf('**'); return i<0?undefined:i; },
  tokenizer(src){
    const m=/^\*\*(?!\s)((?:\\.|`[^`]*`|[^*\\`]|\*(?!\*))+?)(?<!\s)\*\*(?!\*)/.exec(src);
    if(m) return {type:'cjkStrong', raw:m[0], tokens:this.lexer.inlineTokens(m[1])};
  },
  renderer(t){ return '<strong>'+this.parser.parseInline(t.tokens)+'</strong>'; }
}]});
marked.use({renderer:{code(token){
  const text = typeof token==='object'?token.text:token;
  const lang = typeof token==='object'?token.lang:arguments[1];
  if(lang==='mermaid') return '<div class="mermaid">'+text.replace(/</g,'&lt;')+'</div>';
  return false;
}}});
const nav = document.getElementById('nav');
let cur = 0;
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
// Visible text of marked tokens; for Mermaid only the labels, not the diagram code
function plain(t){
  if(!t) return '';
  if(Array.isArray(t)) return t.map(plain).join('');
  const unesc=x=>x.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&amp;/g,'&');
  switch(t.type){
    case 'code': return (t.lang==='mermaid' ? [...t.text.matchAll(/"([^"]*)"|\|([^|"]+)\|/g)].map(m=>(m[1]||m[2]||'').replace(/<[^>]*>/g,' ')).join(' ') : t.text)+' ';
    case 'table': return [t.header,...t.rows].map(r=>r.map(c=>plain(c.tokens)).join('｜')).join(' ')+' ';
    case 'list': return t.items.map(i=>plain(i.tokens)+' ').join('');
    case 'image': return t.text+' ';
    case 'html': return t.text.replace(/<[^>]*>/g,' ');
    case 'space': case 'br': case 'hr': return ' ';
  }
  const x=t.tokens ? plain(t.tokens) : unesc(t.text||'');
  return ['paragraph','heading','blockquote'].includes(t.type) ? x+' ' : x;
}
let INDEX=null;
function getIndex(){  // built on first use: one entry per h2/h3 section; k is the heading index used in links
  return INDEX ||= PAGES.map((p,i)=>{
    if(p.ch<0) return null;
    const secs=[{k:null,no:'',head:'',up:'',body:''}]; let k=0,h2=0,h3=0,up='';
    marked.lexer(p.md).forEach(t=>{
      if(t.type==='heading' && t.depth===1) return;
      if(t.type==='heading' && t.depth<=3){
        const head=plain(t).trim();
        if(t.depth===2){ h2++; h3=0; up=''; } else h3++;
        secs.push({k:k++,no:p.no+'.'+h2+(h3?'.'+h3:''),head,up,body:''});
        if(t.depth===2) up=head;
      } else secs[secs.length-1].body+=plain(t);
    });
    secs.forEach(s=>{ s.head=fold(s.head); s.up=fold(s.up); s.body=fold(s.body.replace(/\s+/g,' ').trim()); });
    return {i,p,title:fold(p.title),secs};
  }).filter(Boolean);
}
function search(terms){
  const res=[];
  getIndex().forEach(d=>{
    const inTitle=terms.map(t=>has(d.title,t)), seen=[...inTitle];
    let secs=[];
    d.secs.forEach(s=>{
      let score=0, own=0, all=true;
      terms.forEach((t,j)=>{
        const h=has(s.head,t), b=findTerm(s.body,t,5).length;
        if(h||b){ own++; seen[j]=true; score+=(h?8:0)+b; }
        else if(!inTitle[j] && !has(s.up,t)) all=false;
      });
      if(own) secs.push({s,score,all});
    });
    if(!seen.every(Boolean)) return;
    if(secs.some(x=>x.all)) secs=secs.filter(x=>x.all);  // else the terms are spread over several sections
    secs.sort((a,b)=>b.score-a.score);
    const score=inTitle.filter(Boolean).length*30+(secs.length?secs[0].score:0)+Math.min(secs.length,10);
    res.push({d,secs,score});
  });
  return res.sort((a,b)=>b.score-a.score);
}
let terms=[];  // current sidebar query
function buildResults(raw){
  const res=search(terms), info=document.createElement('p');
  info.className='sr-info';
  info.textContent = res.length ? res.length+' ファイル・'+res.reduce((n,r)=>n+r.secs.length,0)+' 項目' : '「'+raw.trim()+'」に一致する項目はありません';
  const row=(d,{s})=>{
    const a=document.createElement('a'); a.className='sec'; a.href='#'+d.p.id+(s.k!=null?':'+s.k:'');
    if(s.no){ const n=document.createElement('span'); n.className='num'; n.textContent=s.no; a.append(n); }
    a.append(markedText(s.head,terms));
    const r=ranges(s.body,terms)[0];
    if(r){
      const from=Math.max(0,r[0]-24), to=Math.min(s.body.text.length,r[1]+60), sm=document.createElement('small');
      sm.append(from?'…':'',markedText(s.body,terms,from,to),to<s.body.text.length?'…':''); a.append(sm);
    }
    return a;
  };
  nav.replaceChildren(info,...res.map(({d,secs})=>{
    const box=document.createElement('div'); box.className='sr';
    const a=document.createElement('a'); a.href='#'+d.p.id; a.dataset.i=d.i;
    const n=document.createElement('span'), t=document.createElement('span');
    n.className='num'; n.textContent=d.p.no; t.append(markedText(d.title,terms)); a.append(n,t);
    box.append(a,...secs.slice(0,3).map(x=>row(d,x)));
    if(secs.length>3){
      const more=document.createElement('details'), sum=document.createElement('summary');
      sum.textContent='他 '+(secs.length-3)+' 項目'; more.append(sum);
      more.addEventListener('toggle',()=>more.append(...secs.slice(3).map(x=>row(d,x))),{once:true});
      box.append(more);
    }
    return box;
  }));
  markActive();
}
function runSearch(raw){
  terms=parseQuery(raw);
  if(terms.length) buildResults(raw); else buildNav();
  if(PAGES[cur].ch>=0){ const art=document.getElementById('doc'); unmark(art); if(terms.length) markIn(art,terms); }
}
function onQuery(input,fn){  // ignore half-typed Japanese (IME) input
  input.addEventListener('input',e=>{ if(!e.isComposing) fn(input.value); });
  input.addEventListener('compositionend',()=>fn(input.value));
}
function buildNav(){
  nav.innerHTML='';
  const home=document.createElement('a'); home.href='#'; home.className='home'; home.dataset.i=0; home.textContent='全体目次';
  nav.appendChild(home);
  DATA.chapters.forEach((c,ci)=>{
    const items = PAGES.map((p,i)=>[p,i]).filter(([p])=>p.ch===ci);
    const det=document.createElement('details');
    det.dataset.ch=ci;
    det.open = PAGES[cur].ch===ci;
    const sum=document.createElement('summary');
    sum.innerHTML='<span></span><span class="cnt"></span>';
    sum.firstChild.textContent=(ci+1)+'. '+c.name;
    sum.lastChild.textContent=c.docs.length;
    det.appendChild(sum);
    items.forEach(([p,i])=>{
      const a=document.createElement('a');
      a.href='#'+p.id; a.dataset.i=i;
      a.innerHTML='<span class="num"></span><span></span>';
      a.firstChild.textContent = p.no;
      a.lastChild.textContent = p.title;
      det.appendChild(a);
    });
    nav.appendChild(det);
  });
  markActive();
}
function markActive(){
  nav.querySelectorAll('a').forEach(a=>a.classList.toggle('active', +a.dataset.i===cur));
  nav.querySelectorAll('details').forEach(d=>{
    const on = +d.dataset.ch===PAGES[cur].ch;
    d.classList.toggle('cur', on);
    if(on) d.open = true;
  });
  const act = nav.querySelector('a.active');
  if(act && !terms.length) act.scrollIntoView({block:'nearest'});  // keep the result list where it is
}
let mid=0;
function numberHeadings(art,p){
  // Give every h2/h3 an id (s0, s1, ...); on chapter pages also prefix "chapter.file.h2.h3" numbers
  let h2=0, h3=0;
  const h1=art.querySelector('h1');
  if(p.ch>=0 && h1) h1.insertAdjacentHTML('afterbegin','<span class="hn">'+p.no+'</span>');
  art.querySelectorAll('h2,h3').forEach((h,k)=>{
    h.id='s'+k;
    if(p.ch<0) return;
    let n;
    if(h.tagName==='H2'){ h2++; h3=0; n=p.no+'.'+h2; } else { h3++; n=p.no+'.'+h2+'.'+h3; }
    h.insertAdjacentHTML('afterbegin','<span class="hn">'+n+'</span>');
  });
}
function scrollToSec(sec){
  const el = sec!=null && document.getElementById('s'+sec);
  if(!el){ window.scrollTo(0,0); return; }
  el.scrollIntoView();
  if(!terms.length) return;
  // Coming from a search: if the first hit of this section is below the screen, go to the hit itself
  const next=document.getElementById('s'+(sec+1));
  const hit=[...document.querySelectorAll('#doc mark')].find(m=>el.contains(m) || (el.compareDocumentPosition(m)&4 && !(next && next.compareDocumentPosition(m)&(4|16))));
  if(hit && hit.getBoundingClientRect().bottom>innerHeight-40) hit.scrollIntoView({block:'center'});
}
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const inl=t=>marked.parseInline(t);
let lastDoc=null;
function tocOpenSet(){ try{ return new Set(JSON.parse(localStorage.getItem('tocOpen')||'[]')); }catch(e){ return new Set(); } }
function tocSave(art){ try{ localStorage.setItem('tocOpen', JSON.stringify([...art.querySelectorAll('.toc-doc[open]')].map(d=>d.dataset.id))); }catch(e){} }
function renderToc(art){
  // Global TOC: chapter cards -> filter bar -> files per chapter (collapsible) -> ## rows and ### chips
  const T=DATA.top.toc, open=tocOpenSet();
  let h='<h1>'+esc(document.querySelector('aside h1 a').textContent)+'：全体目次</h1><div class="toc-cards">';
  T.forEach((c,ci)=>{ h+='<a href="#:'+ci+'"><b>'+(ci+1)+'</b><span>'+esc(c.name)+'</span><small>'+esc(c.pages)+' · '+c.docs.length+' ファイル</small></a>'; });
  h+='</div><div class="toc-bar"><input id="tq" type="search" placeholder="目次を絞り込み（例：LoRA、Guardrails、評価）">'
   +'<button type="button" data-act="open">すべて開く</button><button type="button" data-act="close">すべて閉じる</button><span class="hit"></span></div>';
  T.forEach((c,ci)=>{
    h+='<section class="toc-ch" id="s'+ci+'"><h2>'+(ci+1)+'. '+esc(c.name)+'<small>'+esc(c.pages)+'</small></h2>';
    c.docs.forEach((d,di)=>{
      const no=(ci+1)+'.'+(di+1); let h2=0,h3=0,body='',n2=0;
      d.heads.forEach(([lv,text],k)=>{
        if(lv===2){ h2++; h3=0; n2++;
          body+=(body?'</div></li>':'')+'<li><a href="#'+esc(d.id)+':'+k+'"><span class="hn">'+no+'.'+h2+'</span>'+inl(text)+'</a><div class="toc-h3">'; }
        else { h3++; if(!body) body='<li><div class="toc-h3">';
          body+='<a href="#'+esc(d.id)+':'+k+'"><span class="hn">'+no+'.'+h2+'.'+h3+'</span>'+inl(text)+'</a>'; }
      });
      if(body) body+='</div></li>';
      h+='<details class="toc-doc'+(d.id===lastDoc?' last':'')+'" data-id="'+esc(d.id)+'"'+(open.has(d.id)?' open':'')+'>'
        +'<summary><a href="#'+esc(d.id)+'"><span class="hn">'+no+'</span>'+esc(d.title)+'</a><span class="cnt">'+n2+' 項目</span></summary>'
        +'<ol class="toc-h2">'+body+'</ol></details>';
    });
    h+='</section>';
  });
  art.innerHTML=h;
  art.querySelectorAll('.toc-h3:empty').forEach(e=>e.remove());
  art.querySelectorAll('.toc-doc a,.toc-h2 a').forEach(a=>a.folded=fold(a.textContent));
  art.querySelectorAll('.toc-doc').forEach(d=>d.addEventListener('toggle',()=>{ if(!art.querySelector('#tq').value) tocSave(art); }));
  art.querySelectorAll('.toc-bar button').forEach(b=>b.addEventListener('click',()=>{
    art.querySelectorAll('.toc-doc').forEach(d=>{ if(d.style.display!=='none') d.open = b.dataset.act==='open'; });
    if(!art.querySelector('#tq').value) tocSave(art);
  }));
  const q=art.querySelector('#tq'), hit=art.querySelector('.hit');
  onQuery(q,v=>tocFilter(art,parseQuery(v),hit));
}
function tocFilter(art,ts,hit){
  const f=ts.length>0, ok=a=>ts.every(t=>has(a.folded,t));
  const open=tocOpenSet(); let cnt=0;
  unmark(art);
  art.querySelectorAll('.toc-ch').forEach(sec=>{
    let any=false;
    sec.querySelectorAll('.toc-doc').forEach(d=>{
      const tHit = !!f && ok(d.querySelector('summary a'));
      let hHit=false;
      d.querySelectorAll('.toc-h2>li').forEach(li=>{
        const a2=li.querySelector(':scope>a'); const m2 = !f || tHit || (a2 && ok(a2));
        let mc=false;
        li.querySelectorAll('.toc-h3 a').forEach(c=>{ const m=!f || tHit || m2 || ok(c); c.style.display=m?'':'none'; if(f&&ok(c)){mc=true;cnt++;markIn(c,ts);} });
        if(f && a2 && ok(a2)){ cnt++; markIn(a2,ts); }
        li.style.display = (m2||mc)?'':'none'; if(f&&(m2||mc)) hHit=true;
      });
      if(tHit){ cnt++; markIn(d.querySelector('summary a'),ts); }
      const show=!f || tHit || hHit;
      d.style.display=show?'':'none';
      d.open = f ? hHit : open.has(d.dataset.id);
      if(show) any=true;
    });
    sec.style.display=any?'':'none';
  });
  hit.textContent = f ? cnt+' 件' : '';
}
let showRun=0, userMoved=false;
['wheel','touchmove','keydown','pointerdown'].forEach(t=>window.addEventListener(t,()=>{ userMoved=true; },{passive:true}));
async function show(i,sec){
  const run=++showRun; userMoved=false;
  cur=i; const p=PAGES[i];
  const dir = p.ch>=0 ? DATA.chapters[p.ch].dir : '';
  const art=document.getElementById('doc');
  art.className = p.ch<0 ? 'toc' : '';
  if(p.ch<0) renderToc(art); else { art.innerHTML = marked.parse(p.md); numberHeadings(art,p); lastDoc=p.id; }
  buildOutline(art,p);
  art.querySelectorAll('a[href]').forEach(a=>{
    const h=a.getAttribute('href');
    if(/^https?:/.test(h)){ a.target='_blank'; a.rel='noopener'; return; }
    if(h.startsWith('#')) return;
    const m=h.split('#')[0].match(/^(.*?)(?::(\d+))?$/);
    const path=m[1];
    const id = (path in byId) ? path : (dir+'/'+path);
    if(id in byId) a.setAttribute('href','#'+id+(m[2]!=null?':'+m[2]:''));
  });
  if(p.ch>=0 && terms.length) markIn(art,terms);
  const crumb=document.getElementById('crumb');
  crumb.innerHTML='';
  if(p.ch>=0){
    const c=DATA.chapters[p.ch];
    const a1=document.createElement('a'); a1.href='#'; a1.textContent='全体目次';
    const a2=document.createElement('a'); a2.href='#:'+p.ch; a2.textContent=(p.ch+1)+'. '+c.name;
    crumb.append(a1,' / ',a2);
  }
  document.title = p.title;
  const pg=document.getElementById('pager'); pg.innerHTML='';
  const link=(j,cls,label)=>{ const a=document.createElement('a'); if(cls)a.className=cls; a.href='#'+PAGES[j].id;
    a.innerHTML='<small>'+label+'</small>'; a.append(PAGES[j].title); return a; };
  pg.append(i>0 ? link(i-1,'','← 前へ') : document.createElement('span'));
  if(i<PAGES.length-1) pg.append(link(i+1,'next','次へ →'));
  markActive();
  scrollToSec(sec);
  document.getElementById('side').classList.remove('open'); scrim.classList.remove('show');
  const nodes=art.querySelectorAll('.mermaid');
  nodes.forEach(n=>{ n.textContent = n.textContent; n.id='m'+(mid++); });
  try{ await mermaid.run({nodes}); }catch(e){ console.warn(e); }
  art.querySelectorAll('img,.mermaid').forEach(n=>{ n.tabIndex=0; n.title='クリックで拡大'; });
  if(sec==null) return;
  // Diagrams and images shift the layout, so scroll again after each, unless the reader has moved on
  const stay=()=>run===showRun && !userMoved;
  if(stay()) scrollToSec(sec);
  await Promise.all([...art.querySelectorAll('img')].filter(m=>!m.complete).map(m=>new Promise(r=>{ m.onload=m.onerror=r; })));
  if(stay()) scrollToSec(sec);
}
// ---- On-page TOC: highlight the current section while scrolling, smooth-scroll on click ----
// Desktop (>= 1200px): fixed right column. Narrower screens: opened as a bottom sheet from the top bar.
const otl=document.getElementById('otl'), here=document.getElementById('here'), scrim=document.getElementById('scrim');
const totop=document.getElementById('totop'), prog=document.querySelector('#prog i');
const sheetMode=()=>matchMedia('(max-width:1199px)').matches;
let heads=[], links=[], grpOf=[], otlOn=null, otlLock=null, pageTitle='';
function buildOutline(art,p){
  heads = p.ch<0 ? [] : [...art.querySelectorAll('h2,h3')];
  links=[]; grpOf=[]; otlOn=null; otl.innerHTML='';
  pageTitle = p.ch<0 ? '全体目次' : p.no+'  '+p.title;
  closeSheet();
  if(heads.length<2){ otl.hidden=true; here.disabled=true; setHere(-1); return; }
  otl.hidden=false; here.disabled=false;
  const ttl=document.createElement('div'); ttl.className='ttl';
  ttl.innerHTML='<span>このページの目次</span><button type="button" aria-label="閉じる">✕</button>';
  ttl.querySelector('button').addEventListener('click',closeSheet);
  const list=document.createElement('div'); list.className='list';
  otl.append(ttl,list);
  let grp=null, subs=null, gi=-1;
  heads.forEach((h,k)=>{
    const a=document.createElement('a');
    a.href='#'+p.id+':'+k; a.dataset.k=k;
    const c=h.cloneNode(true), n=c.querySelector('.hn');
    if(n){ n.remove(); if(h.tagName==='H2'){ const s=document.createElement('span'); s.className='hn'; s.textContent=n.textContent; a.append(s); } }
    const t=document.createElement('span'); t.textContent=c.textContent.trim(); a.append(t);
    a.dataset.label=(n?n.textContent+'  ':'')+t.textContent;
    if(h.tagName==='H2' || !grp){
      grp=document.createElement('div'); grp.className='grp'; subs=null; gi++; list.append(grp);
      if(h.tagName==='H2'){ grp.append(a); links.push(a); grpOf.push(gi); return; }
    }
    if(!subs){ subs=document.createElement('div'); subs.className='subs'; grp.append(subs); }
    subs.append(a); links.push(a); grpOf.push(gi);
  });
  spy();
}
function setHere(k){
  const t=here.querySelector('.t'); t.textContent='';
  // The top bar shows the ## heading being read (or the page title above the first heading)
  let j=k; while(j>0 && heads[j].tagName!=='H2') j--;
  const label = j>=0 && links[j] ? links[j].dataset.label : pageTitle;
  const m=label.match(/^([\d.]+)\s+(.*)$/);
  if(m){ const b=document.createElement('b'); b.textContent=m[1]; t.append(b, m[2]); } else t.textContent=label;
}
function setOn(k){
  if(k===otlOn) return; otlOn=k;
  links.forEach((a,i)=>a.classList.toggle('on', i===k));
  const g=grpOf[Math.max(k,0)];
  otl.querySelectorAll('.grp').forEach((e,i)=>e.classList.toggle('cur', i===g));
  setHere(k);
  keepVisible();
}
function keepVisible(){
  const a=links[otlOn]; if(!a) return;
  const top=a.offsetTop, pad=sheetMode()?70:40;
  if(top < otl.scrollTop+pad || top > otl.scrollTop+otl.clientHeight-pad) otl.scrollTop = top - otl.clientHeight/3;
}
function spy(){
  const doc=document.documentElement, max=doc.scrollHeight-innerHeight;
  prog.style.width=(max>0?Math.min(100,scrollY/max*100):0)+'%';
  totop.classList.toggle('show', scrollY>600);
  if(otl.hidden || otlLock) return;  // keep the clicked item highlighted while smooth-scrolling
  const line=(sheetMode()?52:0)+120;
  let k=-1;
  for(let i=0;i<heads.length;i++){ if(heads[i].getBoundingClientRect().top<=line) k=i; else break; }
  if(max>0 && scrollY>=max-2) k=heads.length-1;  // at the bottom of the page, highlight the last heading
  setOn(k);
}
function openSheet(){ if(otl.hidden) return; otl.classList.add('open'); scrim.classList.add('show'); requestAnimationFrame(keepVisible); }
function closeSheet(){ otl.classList.remove('open'); if(!document.getElementById('side').classList.contains('open')) scrim.classList.remove('show'); }
let spyRaf=0;
window.addEventListener('scroll',()=>{
  if(otlLock){ clearTimeout(otlLock); otlLock=setTimeout(()=>{ otlLock=null; },150); }
  if(!spyRaf) spyRaf=requestAnimationFrame(()=>{ spyRaf=0; spy(); });
},{passive:true});
window.addEventListener('resize',()=>{ if(!sheetMode()) closeSheet(); });
otl.addEventListener('click',e=>{
  const a=e.target.closest('a'); if(!a) return;
  e.preventDefault();
  const k=+a.dataset.k;
  try{ history.replaceState(null,'',location.href.split('#')[0]+a.getAttribute('href')); }catch(_){}  // update the URL without re-rendering
  setOn(k); closeSheet();
  clearTimeout(otlLock); otlLock=setTimeout(()=>{ otlLock=null; },300);
  heads[k].scrollIntoView({behavior:'smooth', block:'start'});
});
here.addEventListener('click',openSheet);
scrim.addEventListener('click',()=>{ closeSheet(); document.getElementById('side').classList.remove('open'); scrim.classList.remove('show'); });
totop.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));
document.addEventListener('keydown',e=>{ if(e.key==='Escape'){ scrim.click(); } });
// ---- Zoom viewer: click an image or diagram to open it; wheel / pinch / buttons to zoom, drag to pan ----
const zoom=document.getElementById('zoom'), pic=zoom.querySelector('.pic');
let zw=1, zh=1, zs=1, zx=0, zy=0, zfit=1;  // natural size, scale, position, scale that fits the screen
function zoomDraw(){
  // Resize instead of using a CSS scale so that diagrams stay sharp
  const w=zw*zs, h=zh*zs, W=zoom.clientWidth, H=zoom.clientHeight;
  zx = w<=W ? (W-w)/2 : Math.min(0,Math.max(W-w,zx));
  zy = h<=H ? (H-h)/2 : Math.min(0,Math.max(H-h,zy));
  pic.style.width=w+'px'; pic.style.height=h+'px'; pic.style.transform='translate('+zx+'px,'+zy+'px)';
  zoom.classList.toggle('in', zs>zfit*1.01);
}
function zoomTo(s,cx=zoom.clientWidth/2,cy=zoom.clientHeight/2){
  s=Math.min(zfit*8,Math.max(zfit,s));
  zx=cx-(cx-zx)*s/zs; zy=cy-(cy-zy)*s/zs; zs=s; zoomDraw();
}
function zoomFit(){ zfit=Math.min((zoom.clientWidth-24)/zw,(zoom.clientHeight-24)/zh,3); zs=zfit; zoomDraw(); }
function zoomOpen(el){
  const src = el.tagName==='IMG' ? el : el.querySelector('svg');
  if(!src) return;
  if(src===el){ zw=el.naturalWidth; zh=el.naturalHeight; }
  else { const v=src.viewBox.baseVal, r=src.getBoundingClientRect(); zw=v&&v.width||r.width; zh=v&&v.height||r.height; }
  if(!zw || !zh) return;
  const c=src.cloneNode(true); c.removeAttribute('tabindex'); c.removeAttribute('title');
  pic.replaceChildren(c); zoom.showModal(); zoomFit();
}
const docEl=document.getElementById('doc');
docEl.addEventListener('click',e=>{
  const el=e.target.closest('img,.mermaid');
  if(el && !e.target.closest('a') && !String(getSelection())) zoomOpen(el);
});
docEl.addEventListener('keydown',e=>{ if(e.key==='Enter' && e.target.matches('img,.mermaid')){ e.preventDefault(); zoomOpen(e.target); } });
zoom.addEventListener('close',()=>{ pic.replaceChildren(); pts.clear(); zoom.classList.remove('drag'); });
zoom.querySelector('.bar').addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b) return;
  ({in:()=>zoomTo(zs*1.5), out:()=>zoomTo(zs/1.5), fit:zoomFit, close:()=>zoom.close()})[b.dataset.z]();
});
zoom.addEventListener('wheel',e=>{ e.preventDefault(); zoomTo(zs*Math.exp(-e.deltaY*(e.deltaMode?0.05:0.0015)),e.clientX,e.clientY); },{passive:false});
const pts=new Map(); let moved=false, onPic=false;
zoom.addEventListener('pointerdown',e=>{
  if(e.button || e.target.closest('.bar')) return;
  if(!pts.size){ moved=false; onPic=!!e.target.closest('.pic'); } else moved=true;
  pts.set(e.pointerId,{x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY}); zoom.setPointerCapture(e.pointerId);
});
zoom.addEventListener('pointermove',e=>{
  const p=pts.get(e.pointerId); if(!p) return;
  if(!moved && Math.hypot(e.clientX-p.x0,e.clientY-p.y0)<6) return;
  moved=true; zoom.classList.add('drag');
  const o=[...pts].find(([id])=>id!==e.pointerId);
  if(o){  // pinch: keep the midpoint fixed
    const q=o[1], d0=Math.hypot(p.x-q.x,p.y-q.y), d1=Math.hypot(e.clientX-q.x,e.clientY-q.y);
    zx+=(e.clientX-p.x)/2; zy+=(e.clientY-p.y)/2;
    if(d0) zoomTo(zs*d1/d0,(e.clientX+q.x)/2,(e.clientY+q.y)/2);
  } else { zx+=e.clientX-p.x; zy+=e.clientY-p.y; zoomDraw(); }
  p.x=e.clientX; p.y=e.clientY;
});
zoom.addEventListener('pointerup',e=>{
  if(!pts.delete(e.pointerId) || pts.size) return;
  zoom.classList.remove('drag');
  if(moved) return;
  if(!onPic) zoom.close(); else if(zs>zfit*1.01) zoomFit(); else zoomTo(zfit*2.5,e.clientX,e.clientY);
});
zoom.addEventListener('pointercancel',e=>{ pts.delete(e.pointerId); zoom.classList.remove('drag'); });
window.addEventListener('resize',()=>{ if(zoom.open) zoomFit(); });
function route(){
  if(zoom.open) zoom.close();
  const m=decodeURIComponent(location.hash.slice(1)).match(/^(.*?)(?::(\d+))?$/);
  show(m[1] in byId ? byId[m[1]] : 0, m[2]!=null ? +m[2] : null);
}
onQuery(document.getElementById('q'),runSearch);
nav.addEventListener('click',e=>{  // clicking the current result again changes no hash, so scroll by hand
  const a=e.target.closest('a'); if(a && terms.length && a.hash===location.hash){ e.preventDefault(); route(); }
});
document.getElementById('menu').addEventListener('click',()=>{ const o=document.getElementById('side').classList.toggle('open'); scrim.classList.toggle('show',o); });
document.addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT' || zoom.open) return;
  if(e.key==='ArrowRight' && cur<PAGES.length-1) location.hash=PAGES[cur+1].id;
  if(e.key==='ArrowLeft' && cur>0) location.hash=PAGES[cur-1].id || '';
});
window.addEventListener('hashchange',route);
route(); buildNav();
</script>
</body>
</html>
"""


def main():
    chapters = collect()
    data = {"top": top_page(chapters),
            "chapters": [{"dir": c["dir"], "name": c["name"], "docs": c["docs"]} for c in chapters]}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.replace("__TITLE__", SITE_TITLE).replace("__DATA__", payload)
    OUT.write_text(html, encoding="utf-8")
    total = sum(len(c["docs"]) for c in chapters)
    print(f"wrote {OUT.name}: {len(chapters)} chapters, {total} pages")
    for i, c in enumerate(chapters, 1):
        print(f"  {i}. {c['name']} ({c['dir']}, {len(c['docs'])} files)")


if __name__ == "__main__":
    main()
