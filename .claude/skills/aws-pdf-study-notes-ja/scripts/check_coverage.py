"""スライドの内容が .md に漏れなく入っているかを機械的にチェックする。

使い方:
  python check_coverage.py <PDF> <章フォルダ> [<章フォルダ> ...] [--before <バックアップの章フォルダ>]

チェック内容:
  1. ページ網羅: 00_index.md の「出典」範囲の各ページが、どれかの .md の「> 参照ページ:」に含まれるか
     （00_index.md で「収録していない」「未作成」「表紙」と書かれた行のページは除外）
  2. キーワード照合: 各ページのスライド本文から技術用語（サービス名・API 名・略語・数値など）を抜き出し、
     そのページを参照している .md に出てくるかを確認。見つからない語をページごとに表示する
  3. （--before 指定時）統合前の各 .md の本文行が、統合後の章のどこかに残っているか

結果は「要確認の候補」。英語のまま残らない語（日本語に訳した語）も出るので、最後は人がスライドを見て判断する。
終了コード: 0 = 問題なし / 1 = 要確認あり
"""
import re
import sys
from pathlib import Path

import pymupdf

FOOTER = {"sundog-education.com", "datacumulus.com"}
STOP = set("""
a an and are as at be but by can do does for from has have how if in into is it its may more most
no not of on or so than that the their then there these they this to up use used uses using via was
we what when where which who why will with you your our all any also each just like only other out
over same some such very would should could get gets make makes need needs new now one two three way
let lets yes see more about after before both every here into many much own per still them those
through under until while within without well good great best better first next last later
""".split())
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9\-\.\+/_]*[A-Za-z0-9]|\d[\d,\.]*\s?(?:KB|MB|GB|TB|ms|x|%)?")


def page_ranges(text):
    pages = set()
    for a, b in re.findall(r"p\.(\d+)(?:\s*[–\-~]\s*(?:p\.)?(\d+))?", text):
        a = int(a)
        b = int(b) if b else a
        pages.update(range(a, b + 1))
    return pages


def terms(slide_text):
    """スライド本文から照合する語を抜き出す。
    残す語: 大文字を 2 つ以上含む語（DAX, PartiQL, GSIs など）、文中で大文字で始まる固有名
    （文頭・箇条書きの先頭・記号の直後は除く）、数値（2 桁以上か単位付き）。
    1 行目（スライドタイトル）は訳されることが多いので対象外。"""
    out = set()
    body = [l.strip() for l in slide_text.split("\n")
            if l.strip() and not any(f in l for f in FOOTER) and "Rights Reserved" not in l]
    for line in body[1:]:
        line = re.sub(r"^[\W_]+", "", line)          # 箇条書き記号を除く
        for m in TOKEN.finditer(line):
            t = m.group(0).strip(".,").strip()
            if not t:
                continue
            if t[0].isdigit():
                if len(re.sub(r"\D", "", t)) >= 2 or re.search(r"[A-Za-z%]", t):
                    out.add(t)
                continue
            if t.lower() in STOP or len(t) < 2:
                continue
            if len(re.findall(r"[A-Z]", t)) >= 2:
                out.add(t)
                continue
            if t[0].isupper():
                before = line[:m.start()].rstrip()
                if before and before[-1] not in ".:;!?(\"'\u201c\u2013\u2014-/":
                    out.add(t)
    return out


def norm(s):
    return re.sub(r"[\s\*`_,]", "", s).lower()


def found(t, md_all):
    """訳語・表記ゆれも許す：複数形の s、3x → 3倍"""
    cands = {t, t.rstrip("s")}
    m = re.fullmatch(r"(\d+(?:\.\d+)?)x", t)
    if m:
        cands.add(m.group(1) + "倍")
    return any(norm(c) in md_all for c in cands)


def check_chapter(pdf, d):
    problems = 0
    idx = (d / "00_index.md").read_text(encoding="utf-8")
    src = re.search(r"出典：.*?p\.(\d+)[–\-](\d+)", idx)
    start, end = int(src.group(1)), int(src.group(2))
    excluded = set()
    for line in idx.split("\n"):
        if re.search(r"収録していない|表紙|対象外", line):
            excluded |= page_ranges(line)
    files = {f: f.read_text(encoding="utf-8") for f in sorted(d.glob("[0-9][0-9]_*.md")) if f.name != "00_index.md"}
    cover = {}
    for f, md in files.items():
        for line in md.split("\n"):
            if line.startswith("> 参照ページ"):
                for p in page_ranges(line):
                    cover.setdefault(p, set()).add(f)
    print(f"\n=== {d.name}（p.{start}–{end}）")
    for p in range(start, end + 1):
        txt = pdf[p - 1].get_text()
        body = [l for l in txt.split("\n") if l.strip() and not any(x in l for x in FOOTER) and "Rights Reserved" not in l]
        title = body[0].strip() if body else "（本文なし）"
        if p not in cover:
            if p in excluded:
                continue
            if p == start and len(body) <= 3:
                print(f"  [表紙?] p.{p}「{title}」はどのファイルにも参照なし（章の表紙なら問題なし）")
                continue
            print(f"  [未収録] p.{p}「{title}」はどのファイルの『参照ページ』にも含まれない")
            problems += 1
            continue
        md_all = norm("".join(files[f] for f in cover[p]))
        missing = sorted(t for t in terms(txt) if not found(t, md_all))
        if missing:
            print(f"  [語の不足?] p.{p}「{title}」→ {', '.join(missing[:15])}{' …' if len(missing) > 15 else ''}")
            problems += 1
    return problems


def check_merge(before, after):
    """統合前の本文行が統合後のどこかに残っているか（見出し記号・空行・画像番号・参照ページ行は無視）"""
    def lines(md):
        out = []
        for l in md.split("\n"):
            l = l.strip()
            if not l or l.startswith("> 参照ページ") or l.startswith("# "):
                continue
            l = re.sub(r"^#+\s*", "", l)
            l = re.sub(r"\(images/\d\d_", "(images/NN_", l)
            out.append(l)
        return out
    after_text = "\n".join(lines("\n".join(f.read_text(encoding="utf-8") for f in after.glob("[0-9][0-9]_*.md") if f.name != "00_index.md")))
    after_set = set(after_text.split("\n"))
    lost = []
    for f in sorted(before.glob("[0-9][0-9]_*.md")):
        if f.name == "00_index.md":
            continue
        for l in lines(f.read_text(encoding="utf-8")):
            if l not in after_set:
                lost.append((f.name, l))
    print(f"\n=== 統合前後の比較：{after.name}")
    if lost:
        for name, l in lost[:30]:
            print(f"  [消えた行] {name}: {l[:100]}")
    else:
        print("  統合前の本文行はすべて残っている")
    return len(lost)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    before = None
    if "--before" in args:
        i = args.index("--before")
        before = Path(args[i + 1])
        del args[i:i + 2]
    pdf = pymupdf.open(args[0])
    total = 0
    for d in map(Path, args[1:]):
        total += check_chapter(pdf, d)
        if before:
            total += check_merge(before / d.name if (before / d.name).is_dir() else before, d)
    print(f"\n要確認の候補: {total} 件")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
