# AWS Certified Generative AI Developer (AIP-C01) Study Notes

Japanese study notes for the AWS Certified Generative AI Developer – Professional (AIP-C01) exam,
organized by topic, with Mermaid diagrams, tables and slide images.

**Site:** https://minhng3087.github.io/aip-c01/

## Contents

| # | Chapter | Folder |
|---|---|---|
| 1 | Generative AI Fundamentals and Bedrock | [01_generative_ai_fundamentals_and_bedrock](01_generative_ai_fundamentals_and_bedrock/) |
| 2 | Managing Data for Generative AI | [02_managing_data_for_generative_ai](02_managing_data_for_generative_ai/) |
| 3 | Agentic AI | [03_agentic_ai](03_agentic_ai/) |
| 4 | Operational Efficiency and Optimization | [04_operational_efficiency_and_optimization](04_operational_efficiency_and_optimization/) |
| 5 | Managing Models with SageMaker AI | [05_managing_models_with_sagemaker_ai](05_managing_models_with_sagemaker_ai/) |
| 6 | More Tools for Building AI Applications | [06_more_tools_for_building_ai_applications](06_more_tools_for_building_ai_applications/) |
| 7 | Governance and QA | [07_governance_and_qa](07_governance_and_qa/) |
| 8 | Security, Identity, and Compliance | [08_security_identity_and_compliance](08_security_identity_and_compliance/) |
| 9 | Analytics Services You Should Know | [09_analytics_services_you_should_know](09_analytics_services_you_should_know/) |
| 10 | Compute, Container, and Customer Engagement Services You Should Know | [10_compute_container_and_customer_engagement_services_you_should_know](10_compute_container_and_customer_engagement_services_you_should_know/) |
| 11 | Database Services You Should Know | [11_database_services_you_should_know](11_database_services_you_should_know/) |
| 12 | Developer Tools Services You Should Know | [12_developer_tools_services_you_should_know](12_developer_tools_services_you_should_know/) |
| 13 | Machine Learning Services You Should Know | [13_machine_learning_services_you_should_know](13_machine_learning_services_you_should_know/) |
| 14 | Management and Governance Services You Should Know | [14_management_and_governance_services_you_should_know](14_management_and_governance_services_you_should_know/) |
| 15 | Migration and Transfer Services You Should Know | [15_migration_and_transfer_services_you_should_know](15_migration_and_transfer_services_you_should_know/) |
| 16 | Networking and Content Delivery Services You Should Know | [16_networking_and_content_delivery_services_you_should_know](16_networking_and_content_delivery_services_you_should_know/) |
| 17 | Storage Services You Should Know | [17_storage_services_you_should_know](17_storage_services_you_should_know/) |
| 18 | Notes on GenAI Architectural Tradeoffs | [18_notes_on_genai_architectural_tradeoffs](18_notes_on_genai_architectural_tradeoffs/) |

## Repository layout

```
NN_<chapter>/        one folder per chapter, numbered in study order
  00_index.md        chapter metadata (source page range); not shown on the site
  01_<topic>.md ...  one page per topic
  images/            images used by the pages
questions/
  questions.json     question bank of the practice page
  images/            source images of the questions, <id>/<n>.png; not committed, not shown on the site
scripts/
  build_index.py     builds index.html (a single page that embeds every .md) and exam.html
  template/          page.html, css/ and js/ of the site; build_index.py puts them inline
                     in file name order
  exam_template/     page, css and js of the practice page (exam.html)
  package_zip.py     builds the pages, converts images to WebP and zips the site
tests/
  notes.test.js      tests for the notes feature (Node, no dependencies)
  exam.test.js       tests for the practice page (same)
.claude/
  skills/            Claude Code skills: aws-pdf-study-notes-ja (slides to notes),
                     extract-exam-questions (question images to questions.json)
  agents/            study-notes-reviewer (checks the notes against the slides)
.githooks/
  setup.sh           run once after cloning; sets the commit email and turns on the hooks
  pre-commit, pre-push   stop commits made with another email
.github/workflows/
  pages.yml          deploys the site to GitHub Pages on pushes to main (docs-only pushes are skipped)
```

`index.html` and `exam.html` are build outputs and are not committed.

## Updating the site

1. Edit or add `.md` files (and images) in a chapter folder.
2. Commit and push to `main`.
3. GitHub Actions rebuilds and deploys the site (about 3–5 minutes). Progress is shown in the **Actions** tab.

One-time setup: **Settings → Pages → Build and deployment → Source = GitHub Actions**.

## Commit email

Run this once after cloning. It affects this repository only, not the global git settings:

```bash
sh .githooks/setup.sh
```

Commits and pushes are then refused unless the author and committer email is the one in `.githooks/identity.sh`.

## Local preview

```bash
python scripts/build_index.py   # writes index.html and exam.html at the project root
```

Open `index.html` in a browser. An internet connection is required (marked and mermaid are loaded from a CDN).

To build the same package that is deployed:

```bash
pip install pillow
python scripts/package_zip.py --lossless   # -> dist/study_notes_YYYYMMDD.zip (lossless WebP)
```

## Notes

Point at a page title or heading and click 📝 to write a note (Markdown with live preview, saved as you type).
A note can be folded, deleted with undo, and marked 重要 / 要復習 / 理解済み; the mark also shows in the tables of contents.
The **＋ 表** and **＋ 図** buttons insert a table or a Mermaid diagram to edit, and
tables pasted from Excel, Word, Google Sheets or a web page are converted automatically. Notes are stored in the browser and are not part of this repository.

To sync between devices, press **ノート同期** in the sidebar on each device:

1. Create a [classic token](https://github.com/settings/tokens/new?scopes=gist&description=aip-c01-notes) with only the `gist` scope.
2. Paste it and press **接続**. The first device creates a secret gist; the others find it.

- The token is stored in the browser. Do not enter it on a shared device; revoke it on GitHub if a device is lost.
- A secret gist is unlisted, not private: anyone with its link can read it.
- Notes are attached to the file name and heading text. After a heading is renamed, its note moves
  to the end of the page. After a file is renamed, its notes stay in the gist but are not shown.
- If two devices edit the same note before syncing, both versions are kept in it.

To read the notes on another device without a token, press **閲覧用リンクをコピー** in the same dialog on a synced device and open the link there.

- The link holds only the gist id, so the notes cannot be changed with it. Anyone who has it can read all of them; to stop sharing, delete the gist and connect again.
- The browser remembers the link. The notes of that device are hidden, not changed, until **閲覧を終了** is pressed.
- GitHub allows 60 such reads an hour per IP address.

Tests: `node --test tests/notes.test.js tests/exam.test.js`

## Practice questions

`exam.html` (**練習問題** in the sidebar) opens on a question; a menu at the top filters by chapter, and a summary panel shows the questions answered, the correct ones and a button for every question. After answering, each question shows an analysis,
a diagram of each option with why it is right or wrong, a table comparing the options, and links to the matching sections of the notes.
Questions come from `questions/questions.json`; those without an answer are left out. A link whose heading was renamed falls back to the page; the build prints a warning.
The button **Xem tiếng Việt** shows a Vietnamese translation under the question and each option; it is off by default and the choice is remembered.
The button **Sao chép** copies the question and its options as text (the translation instead of the English when it is on), never the answer.
Progress and results are stored in the browser only.

To add questions, give Claude Code the images and run `/extract-exam-questions`. The skill saves them through its own script,
which assigns the ids, copies the images to `questions/images/`, detects duplicates and validates the data.

Tests of that script: `python .claude/skills/extract-exam-questions/scripts/test_add_questions.py`

## Writing rules

- Use `##` / `###` ATX headings only (no setext headings, no HTML headings): heading numbers and the
  table of contents are generated from them.
- Put images in the chapter's `images/` folder and link them as `images/<name>.png`.

## Note

The original course slides are for personal use only and are not included in this repository.
