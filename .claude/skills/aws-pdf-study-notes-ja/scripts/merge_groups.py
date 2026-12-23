"""Merge groups of numbered .md files in a chapter, renumber, rename images, update 00_index.md.
usage: python merge_groups.py <chapter_dir> <config.json>
config: [{"nums":[4,5,6], "title":"...", "slug":"..."}]
"""
import json, re, sys
from pathlib import Path

D = Path(sys.argv[1])
groups = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
IMG = D / "images"
idx_path = D / "00_index.md"
idx = idx_path.read_text(encoding="utf-8")

ROW = re.compile(r"^\| (\d\d) \| \[(.+?)\]\((\d\d_.+?\.md)\) \| (.+?) \|$")
rows = {}
for line in idx.split("\n"):
    m = ROW.match(line)
    if m:
        rows[int(m.group(1))] = {"title": m.group(2), "file": m.group(3), "pages": m.group(4)}
files = {int(f.name[:2]): f for f in D.glob("[0-9][0-9]_*.md") if f.name != "00_index.md"}
assert sorted(files) == sorted(rows), (sorted(files), sorted(rows))


def demote(body):
    out, code = [], False
    for line in body.split("\n"):
        if line.startswith("```"):
            code = not code
        if not code and re.match(r"^#{2,5} ", line):
            line = "#" + line
        out.append(line)
    return "\n".join(out)


def page_span(nums):
    a = re.search(r"p\.(\d+)", rows[nums[0]]["pages"]).group(1)
    b = re.findall(r"(\d+)", rows[nums[-1]]["pages"])[-1]
    return f"p.{a}" if a == b else f"p.{a}–{b}"


# plan: list of units in order, each unit = list of old nums
gstart = {g["nums"][0]: g for g in groups}
ingroup = {n for g in groups for n in g["nums"]}
units, mapping = [], {}
for n in sorted(files):
    if n in gstart:
        units.append(("g", gstart[n]))
    elif n not in ingroup:
        units.append(("s", n))

new_rows, plan = [], []
for i, (kind, u) in enumerate(units, 1):
    if kind == "s":
        mapping[u] = i
        name = f"{i:02d}_{files[u].name[3:]}"
        plan.append((i, name, [u], None))
        new_rows.append(f"| {i:02d} | [{rows[u]['title']}]({name}) | {rows[u]['pages']} |")
    else:
        for n in u["nums"]:
            mapping[n] = i
        name = f"{i:02d}_{u['slug']}.md"
        plan.append((i, name, u["nums"], u))
        new_rows.append(f"| {i:02d} | [{u['title']}]({name}) | {page_span(u['nums'])} |")

# build new contents first (read everything), then delete old, then write
contents = {}
for i, name, nums, g in plan:
    if g is None:
        md = files[nums[0]].read_text(encoding="utf-8")
    else:
        secs = []
        for n in nums:
            lines = files[n].read_text(encoding="utf-8").strip("\n").split("\n")
            body = "\n".join(lines[1:]).strip("\n")
            secs.append(f"## {lines[0][2:].strip()}\n\n{demote(body)}")
        md = f"# {g['title']}\n\n> 参照ページ: {page_span(nums)}\n\n" + "\n\n".join(secs) + "\n"
    md = re.sub(r"\(images/(\d\d)_", lambda m: f"(images/{mapping[int(m.group(1))]:02d}_", md)
    contents[name] = md

# images: two-phase rename to avoid collisions
tmp = []
for f in sorted(IMG.glob("[0-9][0-9]_*")):
    n = int(f.name[:2])
    t = IMG / ("__tmp__" + f"{mapping[n]:02d}_" + f.name[3:])
    f.rename(t)
    tmp.append(t)
for t in tmp:
    t.rename(IMG / t.name[len("__tmp__"):])

for f in files.values():
    f.unlink()
for name, md in contents.items():
    (D / name).write_text(md, encoding="utf-8")

# 00_index: table rows
out, done = [], False
for line in idx.split("\n"):
    if ROW.match(line):
        if not done:
            out.extend(new_rows)
            done = True
        continue
    m = re.match(r"^\| (\d\d) \| (p\..*)$", line)          # 要確認 rows
    if m:
        line = f"| {mapping[int(m.group(1))]:02d} | {m.group(2)}"
    out.append(line)
idx = "\n".join(out)

# 各ファイルの見出し (agentic_ai)
H = re.compile(r"^### (\d\d)\. \[(.+?)\]\((\d\d_.+?\.md)\)$", re.M)
if H.search(idx):
    head, rest = idx.split("## 各ファイルの見出し", 1)
    blocks = {}
    parts = H.split(rest)
    pre = parts[0]
    for k in range(1, len(parts), 4):
        blocks[int(parts[k])] = (parts[k + 1], parts[k + 3].strip("\n"))
    nb = []
    for i, name, nums, g in plan:
        if g is None:
            t, b = blocks[nums[0]]
            nb.append(f"### {i:02d}. [{t}]({name})\n\n{b}")
        else:
            items = []
            for n in nums:
                t, b = blocks[n]
                sub = "\n".join("  " + l if l.strip() else l for l in b.split("\n") if l.strip())
                items.append(f"- {t}\n{sub}")
            nb.append(f"### {i:02d}. [{g['title']}]({name})\n\n" + "\n".join(items))
    idx = head + "## 各ファイルの見出し" + pre + "\n\n".join(nb) + "\n"
idx_path.write_text(idx, encoding="utf-8")
print(json.dumps({f"{k:02d}": f"{v:02d}" for k, v in sorted(mapping.items())}))
