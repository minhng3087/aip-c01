"""スライドの「程度・条件・比較」を表す語（must, may, only, better, some …）が .md で弱まっていないかを調べる。

使い方:
  python -I check_nuance.py <PDF> <章フォルダ> [<章フォルダ> ...] [--pages 222-226] [--all]

チェック内容:
  スライドを箇条書き単位に分け、該当する語を含む文を抜き出す。そのページを「> 参照ページ:」に持つ
  見出しの本文に、対応する日本語（例: must → 必要／必須）が 1 つもなければ [要確認] と表示する。
  --all を付けると、対応する日本語が見つかった文も [訳語あり] として表示する。
  各ページの箇条書き数も表示するので、.md 側の項目と突き合わせるときの目安にする。

限界:
  対応する日本語が同じ見出しの別の文にあるだけでも「訳語あり」になる。画像に入っている文は判定できない。
  親子関係の崩れ、表の列の取り違え、矢印の誤りは検出できない。最後はスライドを見て判断する。
"""
import re
import sys
from pathlib import Path

import pymupdf

FOOTER = ("sundog-education.com", "datacumulus.com", "Rights Reserved")
# (分類, スライド側の語, 対応する日本語)
RULES = [
    ("必須", r"must|have to|has to|required?|needs? to", r"必要|必須|しなければ|べき|required|ないといけ"),
    ("任意・可能性", r"may|might|optional(?:ly)?|if you want", r"可能|できる|使える|こともある|ことがある|場合|オプション|任意|よい|必要なら|かもしれ|OK"),
    ("限定", r"only|just|solely", r"のみ|だけ|しか|限定|限ら|にすぎない|ただの"),
    ("禁止・否定", r"cannot|can['’]t|never|don['’]t|doesn['’]t|aren['’]t|isn['’]t|won['’]t|not|no|without", r"ない|ません|不可|不要|なし|せず|ずに|れず|禁止|非推奨|別物|異なる|避け|回避|未|ではなく"),
    ("比較", r"better|best|more|less|fewer|faster|slower|cheaper|higher|lower|larger|smaller|than", r"より|方が|ほうが|ほど|以上|以下|最も|最適|ベスト|向上|改善|削減|高い|低い|多い|少ない|多く|速い|安い|大きい|小さい|高速|さらに|増|減"),
    ("一部・程度", r"some|most(?:ly)?|usually|typically|often|sometimes|generally|rarely|almost", r"一部|ほとんど|ほぼ|通常|多く|よく|一般|場合|まれ|主に|たいてい|いくつか|こともある|ことがある"),
    ("既定・自動", r"default|automatic(?:ally)?", r"デフォルト|既定|自動|default"),
    ("例外・譲歩", r"although|except|unless|instead", r"ただし|しかし|が、|けれど|除|限り|代わり|ではなく|一方|注意"),
]


# 程度の意味を持たない決まり文句（照合の前に取り除く）
NOISE = re.compile(r"https?://\S+(?:\s-\S+)?|,?\s*and more\b|more sense|no-code|log-only|if not isinstance", re.I)


def pages_of(text):
    out = set()
    for a, b in re.findall(r"p\.(\d+)(?:\s*[–\-~]\s*(?:p\.)?(\d+))?", text):
        out.update(range(int(a), int(b or a) + 1))
    return out


def bullets(page):
    """箇条書きごとに折り返し行をつなげる"""
    out = []
    for l in page.get_text().split("\n"):
        l = l.strip()
        if not l or any(f in l for f in FOOTER):
            continue
        if re.match(r"[•●◦▪‣]", l) or not out:
            out.append(l)
        else:
            out[-1] += " " + l
    return out


def sections(md):
    """(参照ページの集合, 本文) を見出しごとに返す。参照ページがない見出しは親のものを引き継ぐ"""
    out, stack, code = [], {}, False
    cur = [set(), []]
    for l in md.splitlines():
        if l.startswith("```"):
            code = not code
        m = None if code else re.match(r"(#+) (.*)", l)
        if m:
            lv = len(m.group(1))
            stack = {k: v for k, v in stack.items() if k < lv}
            cur = [set(stack[max(stack)]) if stack else set(), [m.group(2)]]
            stack[lv] = cur[0]
            out.append(cur)
        elif l.startswith("> 参照ページ") and out:
            cur[0] = pages_of(l)
            stack[max(stack)] = cur[0]
        else:
            cur[1].append(l)
    return [(p, "\n".join(b)) for p, b in out]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    show_all = "--all" in args
    args = [a for a in args if a != "--all"]
    only = None
    if "--pages" in args:
        i = args.index("--pages")
        a, _, b = args[i + 1].partition("-")
        only = set(range(int(a), int(b or a) + 1))
        del args[i:i + 2]
    pdf = pymupdf.open(args[0])
    total = 0
    for d in map(Path, args[1:]):
        print(f"\n=== {d.name}")
        secs = []
        for f in sorted(d.glob("[0-9][0-9]_*.md")):
            if f.name != "00_index.md":
                secs += [(p, t, f.name) for p, t in sections(f.read_text(encoding="utf-8"))]
        for p in sorted(set().union(*(s[0] for s in secs))):
            if only and p not in only:
                continue
            hit = [s for s in secs if p in s[0]]
            text = "\n".join(s[1] for s in hit)
            items = bullets(pdf[p - 1])
            rows = []
            for b in items:
                if re.search(r"from \w+ import", b):   # コード例
                    continue
                b = NOISE.sub("", b)
                for name, en, ja in RULES:
                    m = re.search(rf"\b(?:{en})\b", b, re.I)
                    if m:
                        ok = re.search(ja, text)
                        if not ok or show_all:
                            rows.append(f"    [{'訳語あり' if ok else '要確認'}] {name}「{m.group(0)}」: {b[max(0, m.start() - 90):m.end() + 90].strip()}")
                            total += not ok
            n = sum(bool(re.match(r"[•●◦▪‣]", b)) for b in items)
            if rows:
                print(f"  p.{p}（箇条書き {n}）{', '.join(sorted({s[2] for s in hit}))}")
                print("\n".join(rows))
    print(f"\n要確認の候補: {total} 件")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
