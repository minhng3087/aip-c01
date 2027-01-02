"""Add extracted questions to the question bank, or check the bank.

  python add_questions.py add <batch.json> [--file questions/questions.json]
  python add_questions.py explain <file.json> [--file questions/questions.json]
  python add_questions.py translate <file.json> [--file questions/questions.json]
  python add_questions.py cite <file.json> [--file questions/questions.json]
  python add_questions.py quotes <file.json>
  python add_questions.py check            [--file questions/questions.json]
  python add_questions.py headings <keyword> [<keyword> ...]

<batch.json> is a list of questions. "id" is the number printed in the image (71 -> "q0071"); without it the next free
number is used. One invalid question rejects the whole batch,
so the bank is never half-written. "source_images" of a new question are paths of image files: "add" copies them to
images/<id>/<n>.<ext> next to the question file and saves those paths. Questions with the same text and options (in any order) are duplicates: one without "id", or with the id of
the saved copy, is merged into it; one with a new id is saved under that id and reported.
"explain" sets the analysis of saved questions: a list of {id, analysis, explanation?}.
"translate" sets the Vietnamese translation of saved questions: a list of {id, vi}.
"cite" sets the check against the AWS documentation of saved questions: a list of
{id, aws_docs, note?} or {id, aws_docs, analysis}.
"quotes" only tests whether the quotes of such a list are on their pages. "add" and "cite" run the same test before saving.
"headings" lists the chapter sections that mention each keyword, to pick analysis.refs without reading whole files.
"""
import argparse
import difflib
import html
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_FILE = ROOT / "questions" / "questions.json"
UNREADABLE = "[không đọc được]"
RANK = {"none": 0, "claude": 1, "image": 2}  # a better source replaces a weaker one
FIELDS = ["question", "options", "select", "answer", "answer_source", "explanation",
          "chapter", "source_images", "needs_review"]
SIMILAR = 0.92
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
ANALYSIS = {"scenario", "requirements", "options", "note", "refs"}  # optional field "analysis"
VISUALS = {"diagrams", "compare"}  # part of every new analysis; questions saved before they existed may lack both
MARKS = ("✓", "✗", "△", "–")
# The page sets the colors, so a diagram only names a class. Statements start a line or follow a semicolon.
FORBIDDEN = re.compile(r"%%\{|(?:^|;)\s*(?:classDef|style|linkStyle|click)\b", re.M)
VERDICTS = ("confirmed", "partial", "contradicts", "not_found")  # what the AWS documentation says about the saved answer
AWS_PAGE = re.compile(r"https://(docs\.)?aws\.amazon\.com/[^\s#]+(#\S+)?")
MIN_QUOTE = 20  # a shorter quote, such as a service name, is on any page and proves nothing
REPEAT_NOTE = re.compile(r"\A\*\*Câu trùng:\*\*[^\n]*\n*")
HEADING = re.compile(r"^#{2,3} +(.+?)\s*#*\s*$", re.M)


class Invalid(Exception):
    pass


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def is_text(v):
    return isinstance(v, str) and bool(v.strip())


def visual_problems(a, keys, answer):
    out = []
    charts, rows = a["diagrams"], a["compare"]
    if not (isinstance(charts, dict) and set(charts) == set(keys) and all(map(is_text, charts.values()))):
        out.append("analysis.diagrams must have a diagram for every option: " + ", ".join(keys))
    else:
        for k, chart in charts.items():
            code = re.sub(r'"[^"]*"', '""', chart)  # labels are free text
            mark = ":::ok" if k in answer else ":::bad"
            if not re.match(r"flowchart (LR|TD)\n", chart):
                out.append(f"analysis.diagrams.{k} must start with the line flowchart LR or flowchart TD")
            if not re.search(mark + r"\b", code):
                out.append(f"analysis.diagrams.{k} must have at least one {mark} box")
            if FORBIDDEN.search(code):
                out.append(f"analysis.diagrams.{k} must not use classDef, style, linkStyle, click, %%{{")
    if not (isinstance(rows, list) and rows and all(
            isinstance(r, dict) and set(r) == {"need", "cells"} and is_text(r["need"]) and isinstance(r["cells"], dict)
            and set(r["cells"]) == set(keys) for r in rows)):
        out.append("analysis.compare must have at least 1 row {need, cells}, with a cell for every option: " + ", ".join(keys))
    elif not all(isinstance(c, str) and c.startswith(MARKS) for r in rows for c in r["cells"].values()):
        out.append("every cell in analysis.compare must start with one of " + " ".join(MARKS))
    return out


def analysis_problems(a, keys, answer, need_visuals):
    if not isinstance(a, dict) or set(a) != ANALYSIS | VISUALS and (need_visuals or set(a) != ANALYSIS):
        return ["analysis must have exactly the fields " + ", ".join(sorted(ANALYSIS | VISUALS))]
    out = visual_problems(a, keys, answer) if "diagrams" in a else []
    if not is_text(a["scenario"]):
        out.append("analysis.scenario is empty")
    if not (isinstance(a["requirements"], list) and a["requirements"] and all(map(is_text, a["requirements"]))):
        out.append("analysis.requirements must have at least 1 requirement")
    if not (isinstance(a["options"], dict) and set(a["options"]) == set(keys) and all(map(is_text, a["options"].values()))):
        out.append("analysis.options must explain every option: " + ", ".join(keys))
    if not isinstance(a["note"], str):
        out.append("analysis.note must be a string")
    if not isinstance(a["refs"], list):
        return out + ["analysis.refs must be an array"]
    for r in a["refs"]:
        if not (isinstance(r, dict) and set(r) == {"page", "heading", "why"} and all(map(is_text, r.values()))):
            out.append("every analysis.refs item must have page, heading, why")
        elif not re.fullmatch(r"\d\d_\w+/\d\d_\w+\.md", r["page"]) or not (ROOT / r["page"]).is_file():
            out.append(f"analysis.refs: no such file {r['page']}")
        elif r["heading"] not in HEADING.findall((ROOT / r["page"]).read_text(encoding="utf-8")):
            out.append(f"analysis.refs: {r['page']} has no ## or ### section named \"{r['heading']}\"")
    return out


def translation_problems(vi, keys):
    """"vi" is the Vietnamese text shown under the original: {question, options: {key: text}}."""
    if not isinstance(vi, dict) or set(vi) != {"question", "options"}:
        return ["vi must have exactly the fields options, question"]
    out = [] if is_text(vi["question"]) else ["vi.question is empty"]
    if not (isinstance(vi["options"], dict) and set(vi["options"]) == set(keys) and all(map(is_text, vi["options"].values()))):
        out.append("vi.options must translate every option: " + ", ".join(keys))
    return out


def best_answer(q):
    """The answer that the page grades by: that of the AWS documentation when it contradicts the image."""
    d = q.get("aws_docs")
    return d["answer"] if isinstance(d, dict) and isinstance(d.get("answer"), list) else q["answer"]


def aws_docs_problems(d, q=None):
    """"aws_docs" is the check of the answer against the AWS documentation: {verdict, docs: [{url, quote, why}]}.
    When it contradicts the image, it also has the answer it supports and the reason: {answer, reason}."""
    rival = isinstance(d, dict) and d.get("verdict") == "contradicts"
    fields = {"verdict", "docs"} | ({"answer", "reason"} if rival else set())
    if not isinstance(d, dict) or set(d) != fields:
        return ["aws_docs must have exactly the fields " + ", ".join(sorted(fields)) + " (answer and reason only with contradicts)"]
    if rival and not is_text(d["reason"]):
        return ["aws_docs.reason is empty"]
    if rival and q:
        keys, a = [o["key"] for o in q["options"]], d["answer"]
        if not isinstance(a, list) or any(k not in keys for k in a) or len(set(a)) != len(a) or len(a) != q["select"]:
            return ["aws_docs.answer must be an array of as many keys from options as select"]
        if set(a) == set(q["answer"]):
            return ["aws_docs.answer must differ from answer when the verdict is contradicts"]
        if q["answer_source"] != "image":
            return ["an answer solved by Claude must be corrected, not marked contradicts"]
    out = [] if d["verdict"] in VERDICTS else ["aws_docs.verdict must be one of " + ", ".join(VERDICTS)]
    if not isinstance(d["docs"], list) or not d["docs"] and d["verdict"] != "not_found":
        return out + ["aws_docs.docs must have at least 1 page, unless the verdict is not_found"]
    for r in d["docs"]:
        if not (isinstance(r, dict) and set(r) == {"url", "quote", "why"} and all(map(is_text, r.values()))):
            out.append("every aws_docs.docs item must have url, quote, why")
        elif not AWS_PAGE.fullmatch(r["url"]):
            out.append(f"aws_docs: {r['url']} is not a page of docs.aws.amazon.com or aws.amazon.com")
        elif len(r["quote"].strip()) < MIN_QUOTE:
            out.append(f"aws_docs: the quote \"{r['quote']}\" is too short, copy a whole sentence")
    return out


def fetch_page(url):
    """Text of an AWS page, or None. The documentation serves every page as Markdown too; a missing page redirects."""
    class Stay(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None
    opener = urllib.request.build_opener(Stay)
    for u in ([url[:-5] + ".md"] if url.startswith("https://docs.") and url.endswith(".html") else []) + [url]:
        for _ in range(2):  # one retry for a dropped connection
            try:
                with opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as res:
                    text = res.read().decode("utf-8", "replace")
                return text if u.endswith(".md") else re.sub(r"(?is)<(script|style)\b.*?</\1>|<[^>]+>", " ", text)
            except urllib.error.HTTPError:
                break
            except OSError:
                continue
    return None


def plain(text):
    """Letters and digits only, without link targets, so that markup and punctuation do not matter."""
    text = re.sub(r"\]\([^)\s]*\)", "]", html.unescape(text))
    return " ".join(re.findall(r"\w+", norm(text).replace("_", " ")))


def quote_problems(items, fetch=fetch_page):
    """Every quote must really be on its page."""
    cited = [(q.get("id", f"position {i}"), d) for i, q in enumerate(items, 1) for d in q.get("aws_docs", {}).get("docs", [])]
    urls = sorted({d["url"].split("#")[0] for _, d in cited})
    with ThreadPoolExecutor(8) as pool:
        pages = {u: t and f" {plain(t)} " for u, t in zip(urls, pool.map(fetch, urls))}
    out = []
    for name, d in cited:
        page = pages[d["url"].split("#")[0]]
        if not page:
            out.append(f"{name}: cannot open {d['url']}")
        elif f" {plain(d['quote'])} " not in page:
            out.append(f"{name}: this quote is not on {d['url']}: {d['quote']}")
    return out


def problems(q, need_visuals=False):
    if not isinstance(q, dict):
        return ["not an object"]
    out = [f"missing field {f}" for f in FIELDS if f not in q]
    out += [f"unknown field {f}" for f in q if f not in FIELDS and f not in ("id", "analysis", "vi", "aws_docs")]
    if out:
        return out
    if not is_text(q["question"]):
        out.append("question is empty")
    opts = q["options"]
    if not (isinstance(opts, list) and len(opts) >= 2 and all(
            isinstance(o, dict) and set(o) == {"key", "text"} and is_text(o["key"]) and is_text(o["text"]) for o in opts)):
        return out + ["options must have at least 2 items of the form {key, text}"]
    keys = [o["key"] for o in opts]
    if len(set(keys)) != len(keys):
        out.append("options has duplicate keys")
    select, answer, source = q["select"], q["answer"], q["answer_source"]
    if type(select) is not int or not 1 <= select <= len(opts):
        out.append("select must be a number from 1 to the number of options")
    if source not in ("none", "claude", "image"):
        out.append("answer_source must be image, claude or none")
    if not isinstance(answer, list) or any(a not in keys for a in answer) or len({str(a) for a in answer}) != len(answer):
        out.append("answer must be an array of keys from options, without repeats")
    elif source == "none" and answer:
        out.append("answer must be empty when answer_source is none")
    elif source != "none" and len(answer) != select:
        out.append(f"answer has {len(answer)} keys but select is {select}")
    if not isinstance(q["explanation"], str):
        out.append("explanation must be a string")
    if not isinstance(q["chapter"], str) or (q["chapter"] and not (
            re.fullmatch(r"\d\d_\w+", q["chapter"]) and (ROOT / q["chapter"]).is_dir())):
        out.append("chapter must be the name of an existing chapter folder, or empty")
    if not (isinstance(q["source_images"], list) and q["source_images"] and all(map(is_text, q["source_images"]))):
        out.append("source_images must have at least 1 image name")
    if "analysis" in q:
        out += analysis_problems(q["analysis"], keys, best_answer(q) if isinstance(answer, list) else [], need_visuals)
    if "vi" in q:
        out += translation_problems(q["vi"], keys)
    if "aws_docs" in q:
        out += aws_docs_problems(q["aws_docs"], q)
    if type(q["needs_review"]) is not bool:
        out.append("needs_review must be true/false")
    elif not q["needs_review"] and UNREADABLE in json.dumps(q, ensure_ascii=False):
        out.append(f"needs_review must be true when the text contains {UNREADABLE}")
    return out


def validate(questions, label, need_visuals=False):
    errors = [f"{label} {i}: {p}" for i, q in enumerate(questions, 1) for p in problems(q, need_visuals)]
    if errors:
        raise Invalid("\n".join(errors))


def load(path):
    if not path.exists():
        return {"version": 1, "questions": []}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        raise Invalid(f"{path}: missing the questions array")
    validate(data["questions"], "Question in file, position")
    ids = [q.get("id") for q in data["questions"]]
    if not all(isinstance(i, str) and re.fullmatch(r"q\d+", i) for i in ids) or len(set(ids)) != len(ids):
        raise Invalid(f"{path}: an id is missing, malformed or duplicated")
    return data


def save(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def identity(q):
    return norm(q["question"]), tuple(sorted(norm(o["text"]) for o in q["options"]))


def answer_texts(q):
    return sorted(norm(o["text"]) for o in q["options"] if o["key"] in q["answer"])


def find_similar(q, bank):
    text = norm(q["question"])
    for old in bank:
        m = difflib.SequenceMatcher(None, norm(old["question"]), text, autojunk=False)
        if m.real_quick_ratio() >= SIMILAR and m.quick_ratio() >= SIMILAR and m.ratio() >= SIMILAR:
            return old["id"]
    return None


def copy_analysis(old, new):
    """Copy the analysis when the option keys mean the same in both; otherwise its texts would name the wrong options."""
    if "analysis" in new and [norm(o["text"]) for o in old["options"]] == [norm(o["text"]) for o in new["options"]]:
        old["analysis"] = new["analysis"]


def copy_translation(old, new):
    """Copy the translation of the same question; the options may be in another order."""
    if "vi" in new and "vi" not in old:
        by_text = {norm(o["text"]): new["vi"]["options"][o["key"]] for o in new["options"]}
        old["vi"] = {"question": new["vi"]["question"], "options": {o["key"]: by_text[norm(o["text"])] for o in old["options"]}}


def copy_aws_docs(old, new):
    """Copy the check of the same question; it is about one answer, so the answers must match."""
    if "aws_docs" in new and "aws_docs" not in old and answer_texts(old) == answer_texts(new):
        old["aws_docs"] = dict(new["aws_docs"])
        if "answer" in new["aws_docs"]:  # the options may be in another order
            wanted = {norm(o["text"]) for o in new["options"] if o["key"] in new["aws_docs"]["answer"]}
            old["aws_docs"]["answer"] = [o["key"] for o in old["options"] if norm(o["text"]) in wanted]


def image_problems(items):
    out = []
    for i, q in enumerate(items, 1):
        for s in q["source_images"]:
            if not Path(s).is_file():
                out.append(f"New question, position {i}: no such image file {s}")
            elif Path(s).suffix.lower() not in IMAGE_TYPES:
                out.append(f"New question, position {i}: {s} must be one of {' '.join(sorted(IMAGE_TYPES))}")
    return out


def attach_images(q, sources, base, copies):
    """Point q at numbered copies in the folder of its id, skipping images it already has. "copies" collects {target: content}."""
    refs = q["source_images"]
    have = [copies.get(base / r) or ((base / r).read_bytes() if (base / r).is_file() else None) for r in refs]
    used = [Path(r).stem for r in refs] + [p.stem for p in (base / "images" / q["id"]).glob("*")]
    n = max((int(u) for u in used if re.fullmatch(r"\d+", u)), default=0)
    for s in map(Path, sources):
        content = s.read_bytes()
        if content in have:
            continue
        n += 1
        ref = f"images/{q['id']}/{n}{s.suffix.lower()}"
        copies[base / ref] = content
        have.append(content)
        refs.append(ref)


def missing_images(bank, path):
    return [s for q in bank for s in q["source_images"] if not (path.parent / s).is_file()]


def merge(old, new):
    """Merge a duplicate into the saved question. Returns the report category."""
    if RANK[new["answer_source"]] > RANK[old["answer_source"]]:
        # Options may be in another order: translate the answer to the saved question's keys
        wanted = answer_texts(new)
        old["answer"] = [o["key"] for o in old["options"] if norm(o["text"]) in wanted]
        for f in ("select", "answer_source", "explanation", "needs_review"):
            old[f] = new[f]
        old.pop("analysis", None)  # it explained the old answer
        old.pop("aws_docs", None)
        copy_analysis(old, new)
        return "updated"
    if new["answer_source"] == old["answer_source"] and answer_texts(new) != answer_texts(old):
        return "conflict"
    if new["answer_source"] == old["answer_source"] and not old["explanation"]:
        old["explanation"] = new["explanation"]
    if new["answer_source"] == old["answer_source"] and "analysis" not in old:
        copy_analysis(old, new)
    return "duplicate"


def note_repeats(bank):
    """Start the note of every repeated question with the numbers of its copies. Safe to run again."""
    groups = {}
    for q in bank:
        groups.setdefault(identity(q), []).append(q)
    for group in groups.values():
        for q in group:
            if "analysis" not in q:
                continue
            others = ", ".join(f"câu {int(o['id'][1:])} ({o['id']})" for o in group if o is not q)
            line = f"**Câu trùng:** nội dung giống {others}." if others else ""
            q["analysis"]["note"] = "\n\n".join(filter(None, [line, REPEAT_NOTE.sub("", q["analysis"]["note"])]))


def id_problems(items, bank):
    """An id must be well formed and must not already belong to another question, saved or in the batch."""
    out = []
    taken = {q["id"]: identity(q) for q in bank}
    for i, q in enumerate(items, 1):
        if "id" not in q:
            continue
        if not isinstance(q["id"], str) or not re.fullmatch(r"q\d{4,}", q["id"]):
            out.append(f"New question, position {i}: id must look like q0071")
        elif taken.setdefault(q["id"], identity(q)) != identity(q):
            out.append(f"New question, position {i}: {q['id']} is already another question")
    return out


def add(items, path):
    if not isinstance(items, list):
        raise Invalid("The batch file must be an array of questions")
    validate(items, "New question, position", need_visuals=True)
    if errors := image_problems(items):
        raise Invalid("\n".join(errors))
    data = load(path)
    copies = {}
    bank = data["questions"]
    if errors := id_problems(items, bank):
        raise Invalid("\n".join(errors))
    by_id = {q["id"]: q for q in bank}
    known = {}
    for q in bank:
        known.setdefault(identity(q), q)
    next_id = max((int(q["id"][1:]) for q in bank + [n for n in items if "id" in n]), default=0) + 1
    report = {k: [] for k in ("added", "duplicate", "updated", "conflict", "repeated", "similar")}
    changed = []
    for new in items:
        twin = known.get(identity(new))
        old = by_id.get(new["id"]) if "id" in new else twin
        if old:
            attach_images(old, new["source_images"], path.parent, copies)
            kind = merge(old, new)
            copy_translation(old, new)
            copy_aws_docs(old, new)
            changed += [old["id"]] * (kind == "updated")
            note = f" (saved {old['answer']}, new image: {answer_texts(new)})" if kind == "conflict" else ""
            report[kind].append(f"{old['id']} <- {', '.join(new['source_images'])}{note}")
            continue
        similar = None if twin else find_similar(new, bank)
        q = {"id": new.get("id") or f"q{next_id:04d}", **{f: new[f] for f in FIELDS}, "source_images": []}
        attach_images(q, new["source_images"], path.parent, copies)
        if "analysis" in new:
            q["analysis"] = new["analysis"]
        for source in filter(None, (new, twin)):
            copy_translation(q, source)
            copy_aws_docs(q, source)
        next_id += "id" not in new
        bank.append(q)
        by_id[q["id"]] = q
        known.setdefault(identity(q), q)
        report["added"].append(q["id"])
        if twin:
            differs = answer_texts(twin) != answer_texts(q)
            report["repeated"].append(f"{q['id']} = {twin['id']}" + (" (DIFFERENT ANSWER)" if differs else ""))
        if similar:
            report["similar"].append(f"{q['id']} is similar to {similar}")
    if bare := [i for i in report["added"] if "vi" not in by_id[i]]:
        raise Invalid("New questions need a Vietnamese translation (vi): " + ", ".join(bare))
    if bare := [i for i in report["added"] + changed if by_id[i]["answer"] and "aws_docs" not in by_id[i]]:
        raise Invalid("Answers must be checked against the AWS documentation (aws_docs): " + ", ".join(bare))
    bank.sort(key=lambda q: int(q["id"][1:]))
    note_repeats(bank)
    validate(bank, "After merging, position")
    (path.parent / "images").mkdir(parents=True, exist_ok=True)
    new_folders = {t.parent for t in copies if not t.parent.exists()}
    try:
        for target, content in copies.items():
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(content)
        save(data, path)
    except BaseException:
        for target in copies:  # new files only: attach_images never picks a name in use
            target.unlink(missing_ok=True)
        for folder in new_folders:
            if folder.is_dir():
                folder.rmdir()
        raise
    return report


def explain(items, path):
    data = load(path)
    bank = {q["id"]: q for q in data["questions"]}
    if not isinstance(items, list):
        raise Invalid("The explain file must be an array of {id, analysis, explanation?}")
    for new in items:
        if not isinstance(new, dict) or not {"id", "analysis"} <= set(new) <= {"id", "analysis", "explanation"}:
            raise Invalid("Every item must have id and analysis, and may have explanation")
        q = bank.get(new["id"])
        if not q:
            raise Invalid(f"No question {new['id']}")
        q.update(new)
        validate([q], f"{new['id']}, position", need_visuals=True)
    note_repeats(data["questions"])
    validate(data["questions"], "After editing, position")
    save(data, path)
    return {"explained": [new["id"] for new in items]}


def translate(items, path):
    data = load(path)
    bank = {q["id"]: q for q in data["questions"]}
    if not isinstance(items, list):
        raise Invalid("The translate file must be an array of {id, vi}")
    for new in items:
        if not isinstance(new, dict) or set(new) != {"id", "vi"}:
            raise Invalid("Every item must have id and vi, nothing else")
        if new["id"] not in bank:
            raise Invalid(f"No question {new['id']}")
        bank[new["id"]]["vi"] = new["vi"]
        validate([bank[new["id"]]], f"{new['id']}, position")
    save(data, path)
    return {"translated": [new["id"] for new in items]}


def cite(items, path):
    data = load(path)
    bank = {q["id"]: q for q in data["questions"]}
    if not isinstance(items, list):
        raise Invalid("The cite file must be an array of {id, aws_docs, note? or analysis?}")
    for new in items:
        if not isinstance(new, dict) or not {"id", "aws_docs"} <= set(new) <= {"id", "aws_docs", "note", "analysis"} or {"note", "analysis"} <= set(new):
            raise Invalid("Every item must have id and aws_docs, and may have either note or analysis")
        q = bank.get(new["id"])
        if not q:
            raise Invalid(f"No question {new['id']}")
        q["aws_docs"] = new["aws_docs"]
        if "analysis" in new:  # needed when the graded answer changes, because the diagrams mark it
            q["analysis"] = new["analysis"]
        if "note" in new:
            if "analysis" not in q:
                raise Invalid(f"{new['id']} has no analysis to hold the note")
            q["analysis"]["note"] = new["note"]
        validate([q], f"{new['id']}, position")
    note_repeats(data["questions"])
    save(data, path)
    return {"cited": [new["id"] for new in items]}


def headings(keyword, root=ROOT, limit=6):
    """Sections (## or ###) that mention the keyword: (page, heading, first matching line). Heading matches come first."""
    key = norm(keyword)
    hits = []
    for path in sorted(root.glob("[0-9][0-9]_*/[0-9][0-9]_*.md")):
        text = path.read_text(encoding="utf-8")
        marks = list(HEADING.finditer(text))
        for m, end in zip(marks, [n.start() for n in marks[1:]] + [len(text)]):
            lines = [ln.strip() for ln in text[m.end():end].splitlines() if key in norm(ln)]
            in_heading = key in norm(m[1])
            if in_heading or lines:
                page = path.relative_to(root).as_posix()
                prose = [ln for ln in lines if "--" not in ln]  # skip Mermaid edges
                hits.append((not in_heading, -len(lines), page, m[1], (prose or lines or [""])[0]))
    hits.sort(key=lambda h: h[:2])
    return [h[2:] for h in hits[:limit]], len(hits)


LABELS = {"cited": "Check against the AWS documentation saved", "explained": "Analysis saved", "translated": "Translation saved", "added": "Added", "duplicate": "Duplicate, skipped", "updated": "Answer updated from a better source",
          "conflict": "DIFFERENT ANSWER, not changed", "similar": "Similar, needs a look",
          "repeated": "Same question under another number, both kept"}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("add")
    p_add.add_argument("batch", type=Path)
    p_explain = sub.add_parser("explain")
    p_explain.add_argument("batch", type=Path)
    p_translate = sub.add_parser("translate")
    p_translate.add_argument("batch", type=Path)
    p_cite = sub.add_parser("cite")
    p_cite.add_argument("batch", type=Path)
    sub.add_parser("quotes").add_argument("batch", type=Path)
    p_check = sub.add_parser("check")
    for p in (p_add, p_explain, p_translate, p_cite, p_check):
        p.add_argument("--file", type=Path, default=DEFAULT_FILE)
    p_headings = sub.add_parser("headings")
    p_headings.add_argument("keywords", nargs="+")
    args = ap.parse_args()
    if args.cmd == "headings":
        for keyword in args.keywords:
            rows, total = headings(keyword)
            print(f"[{keyword}] {len(rows)}/{total} sections")
            for page, heading, line in rows:
                print(f"  {page} | {heading}" + (f" | {line[:140]}" if line else ""))
        return 0
    try:
        if args.cmd != "check":
            items = json.loads(args.batch.read_text(encoding="utf-8-sig"))
            if args.cmd in ("add", "cite", "quotes") and isinstance(items, list):
                checks = [q for q in items if isinstance(q, dict) and "aws_docs" in q]
                if errors := [f"{q.get('id')}: {p}" for q in checks for p in aws_docs_problems(q["aws_docs"])] or quote_problems(checks):
                    raise Invalid("\n".join(errors))
            if args.cmd == "quotes":
                print(f"All quotes of {len(checks)} questions are on their pages")
                return 0
            report = {"add": add, "explain": explain, "translate": translate, "cite": cite}[args.cmd](items, args.file)
            for k, rows in report.items():
                if rows:
                    print(f"{LABELS[k]} ({len(rows)}): " + "; ".join(rows))
        elif not args.file.exists():
            raise Invalid(f"No such file {args.file}")
        bank = load(args.file)["questions"]
    except (Invalid, json.JSONDecodeError, OSError) as e:
        print(f"ERROR, nothing was saved:\n{e}")
        return 1
    count = {s: sum(q["answer_source"] == s for q in bank) for s in ("image", "claude", "none")}
    review = [q["id"] for q in bank if q["needs_review"]]
    print(f"Total {len(bank)} questions in {args.file} | answers from images {count['image']}, inferred by Claude {count['claude']}, none yet {count['none']}")
    bare = [q["id"] for q in bank if q["answer"] and "analysis" not in q]
    if bare:
        print("No analysis yet: " + ", ".join(bare))
    plain = [q["id"] for q in bank if "analysis" in q and "diagrams" not in q["analysis"]]
    if plain:
        print("No diagrams or table yet: " + ", ".join(plain))
    untranslated = [q["id"] for q in bank if "vi" not in q]
    if untranslated:
        print("No Vietnamese translation yet: " + ", ".join(untranslated))
    unchecked = [q["id"] for q in bank if q["answer"] and "aws_docs" not in q]
    if unchecked:
        print("Not checked against the AWS documentation yet: " + ", ".join(unchecked))
    for verdict in VERDICTS[1:]:
        if ids := [q["id"] for q in bank if q.get("aws_docs", {}).get("verdict") == verdict]:
            print(f"AWS documentation, {verdict}: " + ", ".join(ids))
    missing = missing_images(bank, args.file)
    if missing:
        print("Missing image files: " + ", ".join(missing))
    if review:
        print("Needs review: " + ", ".join(review))
    return 0


if __name__ == "__main__":
    sys.exit(main())
