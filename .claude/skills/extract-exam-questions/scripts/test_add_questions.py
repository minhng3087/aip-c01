"""Run: python .claude/skills/extract-exam-questions/scripts/test_add_questions.py"""
import copy, json, tempfile, unittest
from pathlib import Path
from unittest import mock

import add_questions as aq


TMP = tempfile.TemporaryDirectory()  # removed when Python exits


def image(name, data=None):
    """Path of an image file outside the bank, as the user sends it."""
    path = Path(TMP.name) / name
    path.write_bytes(data or name.encode())
    return str(path)


URL = "https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html"


def docs(verdict="confirmed", **kw):
    return {"verdict": verdict, "docs": [{"url": URL, "quote": "Guardrails can filter harmful content", "why": "w", **kw}]}


def against(answer="B"):
    """The check of a question whose image says A while the documentation supports another option."""
    return {**docs("contradicts"), "answer": [answer], "reason": "r"}


def item(**kw):
    base = {
        "question": "Which service filters harmful content?",
        "options": [{"key": "A", "text": "Guardrails"}, {"key": "B", "text": "Lambda"}, {"key": "C", "text": "S3"}],
        "select": 1, "answer": ["A"], "answer_source": "image", "explanation": "",
        "chapter": "", "source_images": [image("1.png")], "needs_review": False,
        "vi": {"question": "Dịch vụ nào?", "options": {"A": "vi A", "B": "vi B", "C": "vi C"}},
        "aws_docs": docs(),
    }
    return {**copy.deepcopy(base), **kw}


REF = {"page": "01_generative_ai_fundamentals_and_bedrock/05_bedrock_guardrails.md", "heading": "Guardrails の機能", "why": "w"}


CHART = 'flowchart LR\n  X["✓ x"]:::ok --> Y["✗ y"]:::bad'  # both marks, so it fits a right and a wrong option


def analysis(**kw):
    return {"scenario": "s", "requirements": ["r"], "options": {"A": "a", "B": "b", "C": "c"},
            "diagrams": {k: CHART for k in "ABC"}, "compare": [{"need": "n", "cells": {"A": "✓ a", "B": "✗ b", "C": "– c"}}],
            "note": "", "refs": [REF], **kw}


def without_visuals(a):
    return {k: v for k, v in a.items() if k not in ("diagrams", "compare")}


class AddTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "q" / "questions.json"

    def add(self, *items):
        return aq.add(list(items), self.file)

    def saved(self):
        return json.loads(self.file.read_text(encoding="utf-8"))["questions"]

    def images(self):
        folder = self.file.parent / "images"
        return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}

    def test_images_are_copied_and_named_after_the_question(self):
        self.add(item(source_images=[image("b.PNG"), image("a.jpg")]), item(question="two"))
        self.assertEqual([q["source_images"] for q in self.saved()],
                         [["images/q0001/1.png", "images/q0001/2.jpg"], ["images/q0002/1.png"]])
        self.assertEqual(self.images(), {"q0001/1.png": b"b.PNG", "q0001/2.jpg": b"a.jpg", "q0002/1.png": b"1.png"})

    def test_a_new_question_needs_a_translation_of_every_option(self):
        plain = {k: v for k, v in item().items() if k != "vi"}
        for bad in (plain, item(vi={"question": "x", "options": {"A": "a"}}), item(vi={"question": "", "options": item()["vi"]["options"]})):
            with self.assertRaises(aq.Invalid):
                self.add(bad)
        self.assertFalse(self.file.exists())

    def test_a_copy_takes_the_translation_in_its_own_option_order(self):
        self.add(item(id="q0001"))
        turned = item(id="q0002", options=[{"key": "A", "text": "S3"}, {"key": "B", "text": "Guardrails"}, {"key": "C", "text": "Lambda"}], answer=["B"])
        del turned["vi"]
        self.add(turned)
        self.assertEqual(self.saved()[1]["vi"], {"question": "Dịch vụ nào?", "options": {"A": "vi C", "B": "vi A", "C": "vi B"}})

    def test_translate_sets_the_translation_of_a_saved_question(self):
        self.add(item())
        vi = {"question": "Mới", "options": {"A": "1", "B": "2", "C": "3"}}
        aq.translate([{"id": "q0001", "vi": vi}], self.file)
        self.assertEqual(self.saved()[0]["vi"], vi)
        for bad in ({"id": "q0009", "vi": vi}, {"id": "q0001", "vi": {"question": "x"}}, {"id": "q0001"}):
            with self.assertRaises(aq.Invalid):
                aq.translate([bad], self.file)
        self.assertEqual(self.saved()[0]["vi"], vi)

    def test_the_same_image_is_not_copied_twice(self):
        self.add(item(), item(source_images=[image("copy.png", b"1.png"), image("2.png")]))
        self.add(item())
        self.assertEqual(self.saved()[0]["source_images"], ["images/q0001/1.png", "images/q0001/2.png"])
        self.assertEqual(self.images(), {"q0001/1.png": b"1.png", "q0001/2.png": b"2.png"})

    def test_an_existing_file_is_never_overwritten(self):
        folder = self.file.parent / "images" / "q0001"
        folder.mkdir(parents=True)
        (folder / "1.png").write_bytes(b"stray")
        self.add(item())
        self.assertEqual(self.images(), {"q0001/1.png": b"stray", "q0001/2.png": b"1.png"})
        self.assertEqual(self.saved()[0]["source_images"], ["images/q0001/2.png"])

    def test_no_images_are_left_when_saving_fails(self):
        with mock.patch.object(aq, "save", side_effect=OSError), self.assertRaises(OSError):
            self.add(item())
        self.assertEqual(list((self.file.parent / "images").iterdir()), [])  # no empty folder either

    def test_missing_images_are_listed(self):
        self.add(item(), item(question="two"))
        (self.file.parent / "images" / "q0002" / "1.png").unlink()
        self.assertEqual(aq.missing_images(self.saved(), self.file), ["images/q0002/1.png"])

    def test_assigns_ids_and_keeps_unicode(self):
        self.add(item(question="Câu một"))
        self.add(item(question="問題二"))
        self.assertEqual([(q["id"], q["question"]) for q in self.saved()], [("q0001", "Câu một"), ("q0002", "問題二")])
        self.assertIn("問題二", self.file.read_text(encoding="utf-8"))

    def test_ids_are_not_reused_after_a_gap(self):
        self.add(item(question="one"), item(question="two"))
        data = json.loads(self.file.read_text(encoding="utf-8"))
        del data["questions"][0]
        self.file.write_text(json.dumps(data), encoding="utf-8")
        self.add(item(question="three"))
        self.assertEqual([q["id"] for q in self.saved()], ["q0002", "q0003"])

    def test_given_ids_are_kept_and_sorted(self):
        self.add(item(id="q0071", question="late"))
        self.add(item(id="q0022", question="early"), item(question="no number"))
        self.assertEqual([q["id"] for q in self.saved()], ["q0022", "q0071", "q0072"])
        self.assertIn("q0022/1.png", self.images())

    def test_a_repeated_question_with_its_own_id_is_kept(self):
        self.add(item(id="q0022"))
        report = self.add(item(id="q0071", source_images=[image("2.png")]))
        self.assertEqual(report["repeated"], ["q0071 = q0022"])
        self.assertEqual([q["source_images"] for q in self.saved()], [["images/q0022/1.png"], ["images/q0071/1.png"]])
        report = self.add(item(id="q0072", answer=["B"]))
        self.assertEqual(report["repeated"], ["q0072 = q0022 (DIFFERENT ANSWER)"])

    def test_repeated_questions_name_each_other_in_their_notes(self):
        self.add(item(id="q0022", analysis=analysis(note="old")), item(id="q0030", question="other", analysis=analysis()))
        self.add(item(id="q0071", analysis=analysis()))
        notes = lambda: [q["analysis"]["note"] for q in self.saved()]
        expected = ["**Câu trùng:** nội dung giống câu 71 (q0071).\n\nold", "", "**Câu trùng:** nội dung giống câu 22 (q0022)."]
        self.assertEqual(notes(), expected)
        aq.explain([{"id": "q0022", "analysis": analysis(note="old")}], self.file)  # a rewritten note keeps the line
        self.assertEqual(notes(), expected)
        self.add(item(id="q0080", analysis=analysis()))
        self.assertEqual(notes()[0], "**Câu trùng:** nội dung giống câu 71 (q0071), câu 80 (q0080).\n\nold")

    def test_sending_the_same_id_again_is_a_duplicate(self):
        self.add(item(id="q0022"), item(id="q0071"))
        report = self.add(item(id="q0071"))
        self.assertEqual((len(report["duplicate"]), report["added"], len(self.saved())), (1, [], 2))
        self.assertTrue(report["duplicate"][0].startswith("q0071"))

    def test_an_id_of_another_question_or_a_malformed_id_is_rejected(self):
        self.add(item(id="q0001"))
        for bad in ([item(id="q0001", question="other")], [item(id="71", question="x")], [item(id=71, question="x")],
                    [item(id="q0002", question="x"), item(id="q0002", question="y")]):
            with self.assertRaises(aq.Invalid):
                self.add(*bad)
        self.assertEqual(len(self.saved()), 1)

    def test_shuffled_options_are_a_duplicate_not_a_conflict(self):
        self.add(item())
        shuffled = item(options=[{"key": "A", "text": "S3"}, {"key": "B", "text": "guardrails "}, {"key": "C", "text": "Lambda"}],
                        answer=["B"], source_images=[image("2.png")])
        r = self.add(shuffled)
        self.assertEqual((len(r["duplicate"]), len(r["conflict"]), len(self.saved())), (1, 0, 1))
        self.assertEqual(self.saved()[0]["source_images"], ["images/q0001/1.png", "images/q0001/2.png"])

    def test_conflicting_answer_is_reported_and_not_overwritten(self):
        self.add(item())
        r = self.add(item(answer=["B"]))
        self.assertEqual(len(r["conflict"]), 1)
        self.assertEqual(self.saved()[0]["answer"], ["A"])

    def test_image_answer_replaces_claude_answer_using_existing_keys(self):
        self.add(item(answer=["B"], answer_source="claude", explanation="guess"))
        r = self.add(item(options=[{"key": "A", "text": "S3"}, {"key": "B", "text": "Guardrails"}, {"key": "C", "text": "Lambda"}], answer=["B"]))
        q = self.saved()[0]
        self.assertEqual((len(r["updated"]), q["answer"], q["answer_source"], q["explanation"]), (1, ["A"], "image", ""))

    def test_claude_answer_never_replaces_image_answer(self):
        self.add(item())
        self.add(item(answer=["B"], answer_source="claude"))
        self.assertEqual((self.saved()[0]["answer"], self.saved()[0]["answer_source"]), (["A"], "image"))

    def test_same_question_with_other_options_is_added_and_flagged(self):
        self.add(item())
        r = self.add(item(options=[{"key": "A", "text": "X"}, {"key": "B", "text": "Y"}], vi={"question": "x", "options": {"A": "X", "B": "Y"}}))
        self.assertEqual((len(r["added"]), len(r["similar"])), (1, 1))

    def test_one_invalid_item_rejects_the_whole_batch(self):
        self.add(item())
        before = self.file.read_bytes()
        bad = {
            "answer key missing from options": item(answer=["Z"]),
            "count differs from select": item(select=2),
            "none with an answer": item(answer_source="none"),
            "unreadable text not flagged": item(question=f"What {aq.UNREADABLE}?"),
            "unknown chapter": item(chapter="99_nope"),
            "unknown field": item(foo=1),
            "duplicate keys": item(options=[{"key": "A", "text": "x"}, {"key": "A", "text": "y"}]),
            "no source": item(source_images=[]),
            "image file missing": item(source_images=[image("1.png"), "nowhere/9.png"]),
            "not an image": item(source_images=[image("1.txt")]),
            "not an object": "x",
        }
        for name, b in bad.items():
            with self.subTest(name), self.assertRaises(aq.Invalid):
                self.add(item(question="new valid one"), b)
            self.assertEqual(self.file.read_bytes(), before)
            self.assertEqual(self.images(), {"q0001/1.png": b"1.png"})

    def test_unknown_answer_is_allowed(self):
        self.add(item(answer=[], answer_source="none", select=1))
        self.assertEqual(self.saved()[0]["answer"], [])


    def test_analysis_is_checked_and_saved(self):
        self.add(item(analysis=analysis()))
        self.assertEqual(self.saved()[0]["analysis"], analysis())
        bad = [analysis(options={"A": "x"}), analysis(requirements=[]), analysis(foo=1),
               analysis(refs=[{**REF, "heading": "nope"}]), analysis(refs=[{**REF, "page": "01_x/01_y.md"}]),
               analysis(refs=[{**REF, "page": "../README.md"}])]
        for a in bad:
            with self.subTest(a), self.assertRaises(aq.Invalid):
                self.add(item(question="other", analysis=a))

    def test_diagrams_and_compare_are_checked(self):
        charts = analysis()["diagrams"]
        row = analysis()["compare"][0]
        bad = {
            "option without a diagram": analysis(diagrams={"A": CHART, "B": CHART}),
            "not a flowchart": analysis(diagrams={**charts, "B": "graph LR\n  X:::bad"}),
            "right option without ok": analysis(diagrams={**charts, "A": 'flowchart LR\n  X["x"]:::bad'}),
            "wrong option without bad": analysis(diagrams={**charts, "B": 'flowchart LR\n  X["x"]:::ok'}),
            "own colors": analysis(diagrams={**charts, "A": CHART + "\n  style X fill:#fff"}),
            "own colors after a semicolon": analysis(diagrams={**charts, "A": CHART + "; classDef ok fill:#fff"}),
            "directive": analysis(diagrams={**charts, "A": CHART + "\n  %%{init: {}}%%"}),
            "no rows": analysis(compare=[]),
            "missing cell": analysis(compare=[{"need": "n", "cells": {"A": "✓ a", "B": "✗ b"}}]),
            "cell without a mark": analysis(compare=[{"need": "n", "cells": {**row["cells"], "B": "no"}}]),
            "only one of the two": {k: v for k, v in analysis().items() if k != "compare"},
            "neither": without_visuals(analysis()),
        }
        for name, a in bad.items():
            with self.subTest(name), self.assertRaises(aq.Invalid):
                self.add(item(analysis=a))

    def test_words_like_style_are_allowed_in_labels(self):
        self.add(item(analysis=analysis(diagrams={**analysis()["diagrams"], "A": 'flowchart LR\n  X["✓ click to style"]:::ok'})))

    def test_saved_questions_without_visuals_stay_valid_until_rewritten(self):
        self.add(item(analysis=analysis()))
        data = json.loads(self.file.read_text(encoding="utf-8"))
        data["questions"][0]["analysis"] = old = without_visuals(analysis())
        self.file.write_text(json.dumps(data), encoding="utf-8")
        self.add(item(question="another one entirely", analysis=analysis()))
        self.assertEqual(self.saved()[0]["analysis"], old)
        with self.assertRaises(aq.Invalid):
            aq.explain([{"id": "q0001", "analysis": old}], self.file)

    def test_new_answer_drops_the_old_analysis(self):
        self.add(item(answer=["B"], answer_source="claude", analysis=analysis()))
        self.add(item())
        self.assertNotIn("analysis", self.saved()[0])

    def test_duplicate_fills_a_missing_analysis_only_with_the_same_keys(self):
        swapped = [{"key": k, "text": t} for k, t in (("A", "S3"), ("B", "Guardrails"), ("C", "Lambda"))]
        self.add(item())
        self.add(item(options=swapped, answer=["B"], analysis=analysis()))
        self.assertNotIn("analysis", self.saved()[0])
        self.add(item(analysis=analysis()))
        self.assertIn("analysis", self.saved()[0])

    def test_explain_updates_saved_questions(self):
        self.add(item(answer_source="claude", explanation="old"))
        aq.explain([{"id": "q0001", "analysis": analysis(), "explanation": "new"}], self.file)
        q = self.saved()[0]
        self.assertEqual((q["explanation"], q["analysis"]), ("new", analysis()))
        with self.assertRaises(aq.Invalid):
            aq.explain([{"id": "q0009", "analysis": analysis()}], self.file)

    def test_a_new_question_needs_a_check_against_the_aws_docs(self):
        plain = {k: v for k, v in item().items() if k != "aws_docs"}
        bad = {
            "missing": plain,
            "unknown verdict": item(aws_docs=docs("sure")),
            "no page": item(aws_docs={"verdict": "confirmed", "docs": []}),
            "no quote": item(aws_docs=docs(quote="")),
            "quote too short to prove anything": item(aws_docs=docs(quote="Guardrails")),
            "not AWS": item(aws_docs=docs(url="https://shapingpixel.com/a")),
            "looks like AWS": item(aws_docs=docs(url="https://docs.aws.amazon.com.evil.com/a.html")),
            "not reviewed by AWS": item(aws_docs=docs(url="https://repost.aws/questions/x")),
        }
        for name, q in bad.items():
            with self.subTest(name), self.assertRaises(aq.Invalid):
                self.add(q)
        self.add(item(aws_docs={"verdict": "not_found", "docs": []}))
        self.assertEqual(self.saved()[0]["aws_docs"]["verdict"], "not_found")

    def test_a_question_without_an_answer_needs_no_aws_docs(self):
        q = item(answer=[], answer_source="none")
        del q["aws_docs"]
        self.add(q)
        self.assertNotIn("aws_docs", self.saved()[0])

    def test_a_copy_takes_the_aws_docs_only_with_the_same_answer(self):
        self.add(item(id="q0001"))
        same, other = item(id="q0002"), item(id="q0003", answer=["B"])
        del same["aws_docs"], other["aws_docs"]
        self.add(same)
        self.assertEqual(self.saved()[1]["aws_docs"], docs())
        with self.assertRaises(aq.Invalid):
            self.add(other)

    def test_a_new_answer_replaces_the_old_aws_docs(self):
        self.add(item(answer=["B"], answer_source="claude", aws_docs=docs("partial")))
        self.add(item())
        self.assertEqual(self.saved()[0]["aws_docs"], docs())

    def test_cite_sets_the_aws_docs_and_note_of_saved_questions(self):
        self.add(item(analysis=analysis(note="old")), item(question="another one entirely", aws_docs=docs("partial")))
        aq.cite([{"id": "q0001", "aws_docs": docs("partial"), "note": "new"}, {"id": "q0002", "aws_docs": docs()}], self.file)
        a, b = self.saved()
        self.assertEqual((a["aws_docs"], a["analysis"]["note"], b["aws_docs"]), (docs("partial"), "new", docs()))
        for bad in ({"id": "q0009", "aws_docs": docs()}, {"id": "q0001"}, {"id": "q0002", "aws_docs": docs(), "note": "no analysis"}):
            with self.subTest(bad), self.assertRaises(aq.Invalid):
                aq.cite([bad], self.file)

    def test_a_contradicted_answer_names_the_answer_of_the_docs(self):
        bad = {
            "no answer": item(aws_docs=docs("contradicts")),
            "same as the image": item(aws_docs=against("A")),
            "unknown key": item(aws_docs=against("Z")),
            "wrong number of keys": item(aws_docs={**against(), "answer": ["B", "C"]}),
            "no reason": item(aws_docs={**against(), "reason": ""}),
            "answer without a contradiction": item(aws_docs={**against(), "verdict": "partial"}),
            "Claude's own answer": item(answer_source="claude", aws_docs=against()),
        }
        for name, q in bad.items():
            with self.subTest(name), self.assertRaises(aq.Invalid):
                self.add(q)
        self.add(item(aws_docs=against()))
        self.assertEqual((self.saved()[0]["answer"], self.saved()[0]["aws_docs"]["answer"]), (["A"], ["B"]))

    def test_diagrams_follow_the_answer_of_the_docs(self):
        ok, no = CHART.replace(":::bad", ""), CHART.replace(":::ok", "")
        for_a, for_b = (analysis(diagrams=dict(zip("ABC", d))) for d in ((ok, no, no), (no, ok, no)))
        self.add(item(analysis=for_a))
        with self.assertRaises(aq.Invalid):
            aq.cite([{"id": "q0001", "aws_docs": against()}], self.file)
        aq.cite([{"id": "q0001", "aws_docs": against(), "analysis": for_b}], self.file)
        self.assertEqual(self.saved()[0]["analysis"], for_b)

    def test_a_shuffled_copy_takes_the_answer_of_the_docs_by_its_text(self):
        self.add(item(id="q0001", aws_docs=against()))
        turned = item(id="q0002", options=[{"key": "A", "text": "Lambda"}, {"key": "B", "text": "Guardrails"}, {"key": "C", "text": "S3"}], answer=["B"])
        del turned["aws_docs"]
        self.add(turned)
        self.assertEqual(self.saved()[1]["aws_docs"]["answer"], ["A"])

    def test_quotes_are_compared_with_the_real_page(self):
        page = "Use [Guardrails](x.html) to `filter`\n**harmful** content &amp; PII."
        fetch = {URL: page}.get
        self.assertEqual(aq.quote_problems([item(id="q0001", aws_docs=docs(quote="Use Guardrails to filter harmful content & PII."))], fetch), [])
        self.assertIn("q0001", aq.quote_problems([item(id="q0001", aws_docs=docs(quote="Guardrails always remove every hallucination"))], fetch)[0])
        self.assertIn("cannot open", aq.quote_problems([item(aws_docs=docs(url=URL + "#x"))], {}.get)[0])
        self.assertEqual(aq.quote_problems([item(aws_docs=docs(url=URL + "#part", quote="to filter harmful content"))], fetch), [])

    def test_headings_finds_sections_by_heading_then_body(self):
        root = self.file.parent.parent
        (root / "01_a").mkdir()
        (root / "01_a" / "01_x.md").write_text("# T\n\n## Body\n\nuses Word Filter\n\n### Word filter\n\ntext\n\n## Other\n", encoding="utf-8")
        rows, total = aq.headings("word  FILTER", root)
        self.assertEqual(rows, [("01_a/01_x.md", "Word filter", ""), ("01_a/01_x.md", "Body", "uses Word Filter")])
        self.assertEqual(total, 2)
        self.assertEqual(aq.headings("missing", root), ([], 0))
        self.assertEqual(len(aq.headings("word filter", root, limit=1)[0]), 1)


if __name__ == "__main__":
    unittest.main()
