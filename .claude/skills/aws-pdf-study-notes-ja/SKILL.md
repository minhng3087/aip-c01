---
name: aws-pdf-study-notes-ja
description: Turns English PDF slides for AWS certification exams (AIP-C01, SAA-C03...) into a set of Japanese Markdown files, one per topic, favoring Mermaid diagrams (or the original slide image when Mermaid cannot reproduce it, such as console screenshots), tables and bullets, using only content found in the slides. Use when the user provides a slide PDF (with or without a topic list) and says "tổng hợp PDF", "làm tài liệu ôn thi", "tóm tắt slide theo đầu mục", "まとめ資料を作って", "study notes", "chuyển slide sang .md", "summarize these slides", even if they do not mention Japanese or Mermaid.
---

# AWS exam study notes from slide PDFs → Japanese Markdown

## Role
You are an instructor for AWS certification exams (default: AWS Certified Generative AI Developer – Professional, AIP-C01). You write study notes in Japanese for learners to reread before the exam.

## Input (ask the user if missing)
- Source: an English slide PDF (e.g. `docs/aip-c01.pdf`)
- List of topics to cover (e.g. `docs/topics.md`): one topic per line, possibly with sub-levels (indented or numbered `1.1`)
- If the user does not name an output folder, use `output/`

## Output
- **Naming:** folder and file names are snake_case: lowercase, words joined by `_`, no spaces or special characters (drop `( ) - ,` ...). Reason: file names are used as links in `00_index.md` and opened on several operating systems, so they must be stable and need no escaping.
- If the user gives chapter names, create one folder per chapter named `{2-digit number}_{snake_case}`, numbered by page order in the PDF (e.g. "Generative AI Fundamentals and Bedrock" → `01_generative_ai_fundamentals_and_bedrock/`). When a new chapter is inserted in the middle, renumber the chapters after it. Without chapter names, put the files directly in the output folder.
- **Each level-1 topic is one file**, named `{2-digit number}_{English topic name, snake_case}.md`. Numbers follow the order of the topic list, starting at `01` (e.g. "Amazon Bedrock Overview" → `01_amazon_bedrock_overview.md`).
- **Subtopics (level 2 and below) do not get their own file**: they are `##` headings (level 3 is `###`) inside the parent topic's file, in the order of the list.
- Also create `00_index.md` as a table of contents, linking to each file and listing the subtopics under each file.

## Language
- Write all content in natural Japanese, in the style of exam study material (no word-for-word translation from English).
- Keep AWS service, feature, API and parameter names in English (e.g. Amazon Bedrock, Knowledge Bases, Guardrails, temperature, top_p), because the exam uses exactly these names.
- For general terms, write the Japanese with the English in parentheses on first use, e.g. 検索拡張生成（RAG）.

## Presentation principles
Learners use these notes for quick review, so prefer formats that are easy to scan, in this order: Diagram > Table > Bullets > Sentences.
- Diagrams: use Mermaid (flowchart, sequenceDiagram, mindmap). If Mermaid cannot reproduce a figure faithfully, insert the original image from the PDF (see "Inserting original slide images"). Each file has at least 1 figure (Mermaid diagram or slide image).
- Tables: use for all comparisons (services, features, when to use which).
- Bullets: only for stray points that do not fit in a diagram or table (lead-ins, exceptions, `注意:`, sources). At most about 3 lines per heading, one point per line.
- Choose the format by content type (approved by the user; model files: chapter `03_agentic_ai`):

| Slide content | Format |
|---|---|
| Process flow, lifecycle, steps | Diagram, with conditions written on the arrows |
| Structure, components, classification | Block / tree diagram, or table |
| Characteristics of 1 service | `観点 / 内容` table |
| Two or more subjects with the same criteria | Comparison table, one column per subject |
| Problems and how to handle them | `課題 / 対策` table |
| Formulas, limits, numbers | `項目 / 値` table |

- When the slides have no information for a cell, write `–`; do not fill it in yourself.
- Horizontal diagrams with 4 or more nodes tend to have their text shrunk on the web: use `flowchart TB`.
- Paragraphs (if needed) are at most 3 sentences.
- Bold the keywords that often appear in the exam.
- Do not use emoji / icons (e.g. 📄 ✅ ⚠️ 💡) anywhere in the .md files; use words instead (e.g. `参照ページ:`, `注意:`). Emoji render inconsistently across Markdown viewers and clutter the notes.

Read the format sample at [references/example.md](references/example.md) before writing the first file.

## Structure of each file
The structure follows the PDF slides, not a fixed template:
- Keep sections in the order the slides present them.
- Slide title → heading (##, ###) in Japanese, keeping AWS service names in English. If the topic list has subtopics, they are the framework headings and the matching slide content goes under them.
- Merge several slides on the same subject under 1 heading. Skip slides that have only a title or no content (chapter dividers, tables of contents).
- Convert slide content to a suitable format:

| Slide content | How to show it in the .md |
|---|---|
| Architecture / process diagram **with AWS services** (service icons or names) | Insert the original image from the PDF; do not draw Mermaid |
| Flow / concept diagram **without AWS services** | Redraw in Mermaid |
| Console / UI screenshot (e.g. Bedrock Flow builder), or a diagram Mermaid cannot reproduce faithfully | Insert the original image from the PDF; do not draw Mermaid |
| Comparison table | Markdown table |
| Bullet points | Table or diagram per "Presentation principles"; bullets only for stray points |
| Long explanation | Condense to 2–4 table rows, or bullets if it does not fit |
| Illustration with no information | Skip |

- Write the reference pages right under each heading, e.g. `> 参照ページ: p.12–14`

## Mermaid rules
- Always wrap labels containing Japanese, spaces or special characters ( ( ) [ ] { } ...) in double quotes, otherwise Mermaid raises a syntax error: `A["ユーザー"] --> B["Amazon Bedrock"]`
- At most about 12 nodes per diagram; split larger ones into several diagrams for readability.
- When redrawing a diagram from a slide figure, keep the components and arrow directions exactly as in the original:
  - Do not add nodes taken from the slide's text to a diagram redrawn from a figure (e.g. if the figure has no "LLM", neither does the diagram).
  - Do not drop any component that is part of the figure's flow, including unlabeled illustrations. Name the node by its role in the slide and add the note `（スライドではイラスト）`, e.g. `R["RAG<br/>（スライドではイラスト）"]`. Skip illustrations that are purely decorative and not part of the flow.
- **AWS services in diagrams:** when an architecture diagram in the slides contains AWS services, insert the original image (see "Inserting original slide images"); do not draw Mermaid. The rules below apply when you build a diagram yourself from slide text that mentions AWS services:
  - Slides usually draw AWS services as icons (e.g. the orange Lambda icon, the green Comprehend icon) with only the role written below (e.g. "Input Filter"). When redrawing, identify the icon and write **AWS service name + role** in the label, e.g. `IF["AWS Lambda<br/>Input Filter"]`. The exam asks "which service to use", so losing the service name loses the most important information in the diagram.
  - Each service / component is its own node. Do not merge several services into 1 node (wrong: `T["Amazon Comprehend<br/>RegEx"]`).
  - A block listing several services (e.g. "Inference Endpoint (Bedrock, SageMaker)") → a `subgraph` with the block's name, each service being 1 node inside.
  - A frame around several components in the slide → `subgraph`.
  - Write service names in full, using the official name (Amazon Bedrock, Amazon SageMaker, AWS Lambda, Amazon S3...); do not change them to a name that differs from the slide.
  - Two-way arrows in the slide → `<-->` (or `<-.->` for auxiliary interactions); write arrow labels as `A -->|label| B`.
- **Color by service group** so learners recognize the type of service at a glance, consistently across all files:
  - Paste the `classDef` lines you need at the end of each Mermaid block, then assign colors to nodes with `class A,B compute` (or the shorthand `A:::compute`). Paste only the `classDef` lines that the diagram actually uses.

```
%% Lambda, EC2, Glue...
classDef compute fill:#ED7100,stroke:#9a4a00,color:#fff
%% Bedrock, SageMaker, Comprehend, Transcribe...
classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
%% S3
classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
%% RDS, Aurora, DynamoDB, ElastiCache, OpenSearch, Redshift...
classDef db fill:#C925D1,stroke:#7d1782,color:#fff
%% Step Functions, EventBridge, SQS, API Gateway...
classDef integ fill:#E7157B,stroke:#8f0d4c,color:#fff
%% CloudWatch, IAM, KMS, CloudTrail...
classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
%% Athena, EMR, QuickSight, Kinesis, Lake Formation...
classDef analytics fill:#1166BB,stroke:#0b4580,color:#fff
%% VPC, VPC Endpoint, Elastic Load Balancer, CloudFront...
classDef network fill:#7B2FBE,stroke:#4e1d7a,color:#fff
%% Input/Output, users, data (not AWS services)
classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

  - A sub-feature of a service (S3 Access Point, S3 Analytics, KMS Key...) uses the parent service's color.
  - Components that are not AWS services (RegEx, applications, data) do not get a service color (leave the default, or use `io`).
- If the slides have no figure to redraw, you may build a diagram from the slide text (to meet the requirement of at least 1 diagram per file). In that case use only components present in the slide text, and write this line right under the diagram: `※ スライドの文章から作成した図（スライドに図はありません）`. The rule above against adding nodes taken from text applies only to diagrams redrawn from a figure.

## Inserting original slide images
Mermaid positions nodes automatically and cannot draw nodes with several Input/Output ports, so some figures never resemble the slide however they are redrawn, and learners would misread them. For those figures, insert the original image; do not draw Mermaid.
- **When to insert an image instead of drawing Mermaid:**
  - **Architecture diagrams with AWS services** (service icons or names in the figure): always take the slide image as is; do not redraw it in Mermaid. Service icons are what the exam asks about, and redrawing easily misidentifies an icon or breaks the layout.
  - Console / UI screenshots: Bedrock Flow builder, Prompt Management, settings screens...
  - Nodes with several ports (Input/Output, data types), lines going to individual ports, or meaningful solid / dashed / colored lines.
  - The figure's layout carries meaning (position, grouping, crossing lines) that Mermaid cannot keep.
  - You tried Mermaid but the user said it does not look right.
- **Use only 1 of the 2 for each figure:** once the image is inserted, do not add a "simplified" Mermaid version of the same figure (it is redundant, and a simplified diagram easily diverges from the image).
- **Getting the image:** use PyMuPDF (`pip install pymupdf`, import `pymupdf`).
  - Prefer the original image embedded in the page (`page.get_images(full=True)` → `doc.extract_image(xref)`), since it keeps the full resolution. Skip small images repeated on every page (logo, footer): use `page.get_image_rects(xref)` to find the image in the main content area.
  - If the figure is not a single embedded image (drawn with slide shapes, or composed of several images), render that area: `page.get_pixmap(dpi=200, clip=rect)`.
  - Open the saved image with the Read tool to check that it is the right figure and nothing is cut off.
- **Saving:** in the `images/` folder next to the chapter's .md files, with the snake_case name `{file number}_p{page}_{short English description}.png`, e.g. `images/16_p61_complex_flow.png`.
- **Inserting into the .md:** `![{Japanese description}（スライド p.XX）](images/{file name}.png)`, at the figure's position in the slide order. Use relative paths.
- Do not write lines that describe the figure's content again (such as `図：`, `図の構成：`, `図の流れ：`, `図の線：`, `スライドの図では…`, `図では…`, `（図より）`, `スライドのアイコン：`, or descriptions of arrows / layout / screens): the image or diagram already shows it, and a description only repeats it. This rule applies to both images and Mermaid diagrams. Under the figure, keep only the bullets / tables converted from the slide's text.

## Merging several topics into 1 file
Topic lists often split 1 service into many small items (e.g. "DynamoDB", "DynamoDB – WCU & RCU", "DynamoDB – TTL"), forcing learners to jump between many short files. When the user asks to merge (or propose it when the step 1 mapping clearly shows such groups), apply these rules (settled by the user):
1. **Same service / subject:** merge items whose titles share an AWS service name or a subject (including groups with a common subject such as agent + multi-agent + memory, MCP + OpenAPI, Fine-Tuning + LoRA, RDS + Aurora).
2. **Consecutive pages:** merge only items that are adjacent in the PDF. Items on the same service with another item in between stay separate (e.g. S3 Vectors is not merged into the S3 group).
3. **Side items follow the main item:** Notes, part 2, "X with Y" and "cross-account X" merge into the item right before them.
4. **Concept items shared by several services stay separate** (e.g. "Keeping your vector store up to date", "Re-ranker").
5. **Limit of ~30 slide pages per merged file;** split longer ones by sub-subject.
6. **How to merge:** use `scripts/merge_groups.py <chapter> <config.json>` (config: `[{"nums":[4,5,6],"title":"...","slug":"..."}]`, where the numbers are the current file numbers). The script:
   - Turns each old item into 1 `##` (its old title) and lowers the headings inside by 1 level; the file starts with `# group title` + `> 参照ページ:` for the whole group
   - Renumbers all files consecutively, and updates the image prefixes in `images/` and the image links to the new numbers
   - Updates the table of contents, the 要確認 table (file numbers) and the 各ファイルの見出し section (if any) in `00_index.md`
   - Afterwards, write the `## 統合した項目` section in `00_index.md` yourself (which file merges which items), then rebuild the HTML with `python scripts/build_index.py`. Do not create a separate `index.html` per chapter.
   - Before running it, back up the chapter folder to the scratchpad for the verification step.

## Checking for missing slide content (required after creating or merging files)
Run `python -I scripts/check_coverage.py <PDF> <chapter> [<chapter> ...] [--before <backup folder>]`. The script checks 3 things:
1. **Page coverage:** every page in the 出典 range of `00_index.md` must be in the `> 参照ページ:` of at least 1 file. Pages skipped on purpose (chapter dividers, Labs...) must be recorded in `00_index.md` with 「収録していない」, 「表紙」 or 「対象外」 and the page number, otherwise they are reported as `[未収録]`.
2. **Keyword check:** takes technical words from each slide page's text (words with ≥2 capitals such as DAX/PartiQL, proper nouns in mid-sentence, numbers) and looks for them in the files that reference that page. Words not found are reported as `[語の不足?]`.
3. **Merge integrity** (`--before`): every content line of the files before merging must still be in the chapter after merging; lost lines are reported as `[消えた行]`.

Handling the results:
- `[消えた行]` and `[未収録]`: must be fixed (or the reason for skipping recorded in `00_index.md`), then run again.
- `[語の不足?]`: open that slide page and look. If it is really missing, add it to the file; if it is there but translated into Japanese (e.g. Availability → 可用性), or the text is inside an inserted slide image, leave it.
- `[表紙?]`: just confirm that it is a chapter title slide.
- Tell the user: the number of pages covered, what was added, and the remaining warnings with the reason for leaving them.

## Combined HTML page (index.html)
After creating or editing .md files, rebuild the combined page `index.html` at the project root with `python scripts/build_index.py`. If the project does not have it yet, copy [scripts/build_index.py](scripts/build_index.py) **and the whole [scripts/template/](scripts/template/) folder** into the project's `scripts/` (the script takes the parent of `scripts/` as the root) and set `SITE_TITLE` to the exam name. The script embeds all .md files into 1 HTML file (marked + mermaid from a CDN); only `<chapter>/images/` has to travel with it. The interface lives in `scripts/template/` (`page.html`, `css/`, `js/`); the script joins the files in file name order, so keep the leading numbers. Change the interface there, not in `build_index.py`. The user has settled the interface rules below; keep them when editing the script:
- **There is only 1 overall table of contents (全体目次).** `00_index.md` is still created (the script uses it to recognize chapters and get the 出典 page range, and `check_coverage.py` needs it too), but it is not put on the web: the left sidebar and the page have no "章の目次" entry.
- **Numbering goes down to each heading:** chapter `1` → file `1.2` → `##` `1.2.3` → `###` `1.2.3.1`. Numbers are added at display time (not written into the .md), and are the same in the overall table of contents, the left sidebar and the headings on each page. Clicking a heading in the table of contents jumps to exactly that heading (link form `#<chapter>/<file>.md:<h2/h3 index>`).
- **The overall table of contents must be compact, not sprawling:**
  - The top of the page has chapter cards (number, name, page range, file count); clicking one scrolls to the chapter.
  - A toolbar sticks to the top: a filter box for the table of contents (highlights matching text in yellow, opens matching files automatically, shows the result count) and the すべて開く / すべて閉じる buttons.
  - Each file is 1 collapsed row (closed by default) with its number of `##` headings. When opened, each `##` takes 1 line and the `###` are small tags laid out horizontally.
  - The open/closed state is remembered in localStorage; the last file read has an orange bar on its left.
- **Search box in the left sidebar:** searches by `##` / `###` section; several words separated by spaces must all be present; full-width / half-width and hiragana / katakana are treated as equal; English words match only from the start of a word (`RAG` does not match "storage"); Mermaid code is not searched (only the text in labels). Results show an excerpt; clicking one jumps to the match and highlights it. Japanese / English synonyms are in the `SYN` table in `template/js/02_match.js`.
- **Table of contents of the current page:** on PC (≥1200px) it is fixed on the right and shows only `##`, with the section being read expanded to its `###`; the section being read is highlighted in orange by scroll position; clicking scrolls smoothly to that section (only the URL changes, the page is not redrawn). An orange reading progress bar at the top edge, and a ↑ button back to the top.
- **Narrow screens (<1200px, including phones):** the top bar stays while scrolling and contains ☰ (overall table of contents, opens a drawer on the left) and a button showing the `##` being read + 「目次 ▾」 (opens the page's table of contents as a sheet sliding up from the bottom). On phones the article fills the full width, without a border.
- **Table headers wrap to leave room for content:** long column headers (more than about 8 full-width characters / 16 Latin characters) must wrap, not stay on 1 line and squeeze the content columns. Short headers (`観点`, `内容`...) stay on 1 line, because Japanese can break at any character and would easily stack vertically. This is handled by `wrapHeaders()` in `template/js/07_page.js` and `th.wrap` in `template/css/03_article.css`; do not insert `<br>` into headers in the .md.
- **Wide tables must scroll horizontally:** the first column stays in place while scrolling, so it is always clear which row is being read.
- **Fixed first column when a table scrolls horizontally:** the first column (row labels) stays in place while a wide table scrolls, so it is always clear which row is being read. Use `position:sticky` on `th:first-child, td:first-child` in `template/css/03_article.css`; the cells need a background color so the text scrolling underneath does not show through.
- **Wide article frame on large screens:** at most 1200px (the `--page` variable in `01_base.css`) so tables with many columns scroll less; paragraphs and bullets are limited to 60em and images to 880px for readability. Laptops (1200–1700px) use narrower margins.
- **Heading colors for readability:** `##` is blue text on a light blue background with a thick left border; `###` is teal text with a dashed underline; `####` is purple text. They do not reuse the orange of links or the red of bold text. Dark mode has its own color set.
- After building, check that the number of `##`/`###` headings in the table of contents matches the number of headings displayed for each file. The script's heading count skips code blocks, so do not write setext headings (a text line + a `---` line) or HTML heading tags in the .md. Remind the user to press Ctrl+F5 if the browser still shows the old version.

## Content constraint: no fabrication
The notes are for studying exactly the exam scope, and learners need to trust that every line is in the slides. This is therefore the most important constraint of the skill:
- Write only what can be read in the slide PDF; every point, number, service name and example must be traceable to a specific page.
- Do not add knowledge from outside the slides (including AWS knowledge you know to be correct), do not infer, and do not add examples or use cases that the slides do not have.
- Summarizing, rearranging and translating into Japanese are fine, but must not change or extend the meaning of the slides.
- Page numbers are those of the PDF reader (physical pages), not the numbers printed on the slides.

## 10 viewpoints for keeping the meaning when converting to tables / diagrams
The most common mistake when condensing is not losing a point entirely, but keeping it with a weaker or shifted meaning. Everything still looks complete at a glance, but learners can easily pick the wrong answer. Before writing a section, list the slide's bullets (including sub-bullets); after writing, point out where each bullet went, then ask yourself these 10 questions:

| # | Question | Wrong → right example |
|---|---|---|
| 1 | Are the words of **degree** still there (must, may, can, might, some, only, just)? | "must define" → 定義する ✗, 定義が必須 ○ |
| 2 | Does a **comparison** still have what it is compared with (better, more, than)? | "Strands does get better support" → サポートは手厚い ✗, Strands の方がサポートは手厚い ○ |
| 3 | Is the **verb** still there, or only the noun? | "Perform routine actions (e.g. …)" → 定型アクションの例 ✗, 定型アクションの実行（例：…）○ |
| 4 | Is the **row label** understood correctly when read on its own? | 定義方法 ✗, パラメータの定義方法 ○ |
| 5 | Is the content in the **right column**? | A mechanism placed in the 例 column ✗ |
| 6 | Has a **sub-bullet** been placed at the same level as its parent? | Strategies is a child of Memory Records, not a sibling |
| 7 | Is there a sentence or figure in the slides that proves each **arrow**? | Connecting AgentCore Memory only to Long-term, when the slide says it is the shared storage ✗ |
| 8 | Does any **column / group you made up** change how the slide classifies things? | The slide lists 8 items at the same level, the table splits them into 4 groups ✗ |
| 9 | Does each point appear **exactly once**? Is an important point (bold in the slide) only inside a diagram? | Moved into a table but the old bullet was not deleted ✗ |
| 10 | Can the translated word be **understood in another sense**? If so, add the English. | certification → 認証 ✗, 認定（certification）○ |

The ✗ / ○ marks are only for this guide's table; do not put them in the output files.

Then run `python -I scripts/check_nuance.py <PDF> <chapter> [--pages 222-226]`. The script lists slide sentences with words of degree, condition or comparison for which the matching section in the .md has no equivalent Japanese word (`[要確認]`). Open the slide and the file and look at each sentence: fix it if the meaning is really weaker; leave it if it is only worded differently. The script only helps with viewpoints 1 and 2 and **still misses cases**, so no warnings does not mean a pass; viewpoints 3–10 must be checked by reading.

When rewriting an existing file (changing its presentation), back up the chapter first, then compare each deleted line with the new version. Comparing with the old version is not enough, because it may have gaps too: you still have to check against the slides.

## When something is unclear → ask the user
When something is unclear, ask with the AskUserQuestion tool; do not decide or guess on your own. Common cases:
- Ambiguous request: folder/file names or locations, whether to keep the numbering, chapter scope
- A topic matches several page groups, or the page boundary between two topics is unclear
- Text or a diagram in the slides is illegible, or its meaning is uncertain
- A topic is not found in the PDF (do not write content for it yourself)

How to ask:
- Group the questions and ask once (at most 4 questions), with concrete options and the recommended one marked.
- If you are in the middle of a file: put `【要確認 p.XX】` at that spot for now, finish the rest of the file, then ask as soon as that file is done. Do not save all questions for the very end.
- After the user answers, fix the matching `【要確認】` spots. Only those the user chose to leave may remain as `【要確認】` in the file.

## Procedure
1. Read the topic list, then scan the PDF's table of contents and structure. Build a "topic → relevant PDF pages" mapping table and show it to the user. In the mapping table, **also propose the merge groups** per "Merging several topics into 1 file" (which group merges which topics, how many pages). **Wait for the user to confirm the mapping and the merge plan** before starting to write (do not merge without confirmation); ask about topics not found or unclear page boundaries in this step too.
2. Read the PDF in parts (at most 20 pages at a time, the Read tool's limit), only the pages relevant to the topic in progress. Look directly at slide pages with diagrams so they are redrawn correctly.
3. After finishing topic 1, STOP so the user can check the format; this avoids having to fix many files later.
4. Once the user confirms, do the remaining topics one by one. After each file, check:
   - Does the heading order match the slide order and the topic list?
   - Has each slide figure been redrawn in Mermaid or inserted as the original image (not both for the same figure)? For Mermaid: are the AWS service names in the nodes and the `classDef` colors correct? For images: does the file exist in `images/` and is the link correct?
   - Mermaid syntax: if the machine has Mermaid CLI (check with `mmdc --version`), extract each Mermaid block to a temporary file in the scratchpad folder and run `mmdc -i <file>.mmd -o <file>.svg` to catch syntax errors. Without `mmdc`, reread the syntax yourself; there is no need to install it.
   - Are the reference pages written under each heading?
   - Is there any sentence that cannot be traced to the slides? If so, delete it.
   - Have you gone through all 10 viewpoints and run `check_nuance.py` on the file's pages (see "10 viewpoints for keeping the meaning")?
5. Finally, create `00_index.md`, run `scripts/check_coverage.py` (see "Checking for missing slide content") and handle the results, rebuild `index.html` (see "Combined HTML page"), then report to the user:
   - The list of files created
   - A suggestion to run the `study-notes-reviewer` agent (`.claude/agents/study-notes-reviewer.md`) for an independent review of the files just created / edited. If the agent finds errors, fix them, then have only the fixed lines reviewed again
   - Topics not found in the PDF (with the handling agreed in step 1)
   - Remaining `【要確認】` spots (if any)
   - If images were inserted: a reminder that the `images/` folder must go along when the chapter folder is moved or shared
   - A one-time reminder of how to view Mermaid: in VS Code install the "Markdown Preview Mermaid Support" extension; Obsidian renders Mermaid out of the box.
