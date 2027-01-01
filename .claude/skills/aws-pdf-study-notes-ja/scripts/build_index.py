"""Build index.html (at the project root) that bundles the Markdown of every chapter.

Usage: python scripts/build_index.py
- The project root is the folder above scripts/ (or the script's own folder if it is not in scripts/).
- A folder containing 00_index.md is a "chapter". Chapters are ordered by the start page in the
  "出典" (source) line of 00_index.md.
- 00_index.md itself is not shown on the site. A single global TOC lists chapter -> file -> ## -> ###
  with sequential numbering.
- Markdown is embedded in the HTML, so index.html plus each chapter's images/ folder is all you need
  (marked / mermaid are loaded from a CDN, so an internet connection is required).
- The page itself (HTML, CSS, JS) lives in template/ next to this script and is put inline by template().
- Re-run this script after adding or editing a chapter.
"""
import json
import re
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parent if _HERE.name == "scripts" else _HERE
OUT = ROOT / "index.html"
TEMPLATE_DIR = _HERE / "template"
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


def template() -> str:
    """page.html with every css/*.css and js/*.js put inline, in file name order.
    The JS files share one <script> scope, so the number prefixes decide the load order."""
    def join(pattern):
        return "".join(f.read_text(encoding="utf-8") for f in sorted(TEMPLATE_DIR.glob(pattern)))
    page = (TEMPLATE_DIR / "page.html").read_text(encoding="utf-8")
    return page.replace("__CSS__", join("css/*.css")).replace("__JS__", join("js/*.js"))


def main():
    chapters = collect()
    data = {"top": top_page(chapters),
            "chapters": [{"dir": c["dir"], "name": c["name"], "docs": c["docs"]} for c in chapters]}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = template().replace("__TITLE__", SITE_TITLE).replace("__DATA__", payload)
    OUT.write_text(html, encoding="utf-8")
    total = sum(len(c["docs"]) for c in chapters)
    print(f"wrote {OUT.name}: {len(chapters)} chapters, {total} pages")
    for i, c in enumerate(chapters, 1):
        print(f"  {i}. {c['name']} ({c['dir']}, {len(c['docs'])} files)")


if __name__ == "__main__":
    main()
