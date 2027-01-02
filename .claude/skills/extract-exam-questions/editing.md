# Editing a saved question

Find the question with Grep `"id": "q0001"` (or a phrase from the question), then read only that part of `questions.json`, not the whole file. Step numbers and writing rules are in `SKILL.md`, including "Drawing the diagrams and comparison table".

Questions saved earlier may lack `diagrams` and `compare` (the `check` command lists them on the "No diagrams or table yet" line). When rewriting the analysis of such a question, you must add both and shorten `options`.

- **Analysis:** create a file `[{"id": "q0001", "analysis": {...}, "explanation": "..."}]` (`explanation` is optional), then run `add_questions.py explain <file.json>`.
- **Check against the AWS documentation:** create a file `[{"id": "q0001", "aws_docs": {...}, "note": "..."}]` (`note` is optional and replaces the saved note; leave out the `**Câu trùng:**` line; when the verdict becomes or stops being `contradicts`, give the whole `analysis` instead of `note`, because the diagrams follow the graded answer), then run `add_questions.py cite <file.json>`. `check` lists the questions that have none.
- **Translation:** create a file `[{"id": "q0001", "vi": {"question": "...", "options": {"A": "..."}}}]`, then run `add_questions.py translate <file.json>`. When the text of `question` or an option is corrected, correct `vi` too.
- **The user sends an answer image later** (an image with only the answer and explanation): identify the matching saved question; ask if it is unclear which one. Create a batch with `question` and `options` copied from the saved question, the new answer, `answer_source: "image"`, `source_images` set to the full path of the answer image (the script copies it and adds it to the saved ones), and `explanation` and `analysis` rewritten, then run `add`. An inferred answer will be replaced; if the script reports `DIFFERENT ANSWER`, ask the user which answer to keep.
- **When the answer changes, review `chapter`**: the script does not change this field; fix it with Edit if the new answer belongs to another chapter.
- **A copying mistake, or an answer changed by the user's decision:** change exactly that field in `questions.json` with Edit, then run `add_questions.py check`. If the answer changes, `analysis`, `explanation` and `aws_docs` must be rewritten too; for an official answer provided by the user, write `answer_source: "image"` so the page drops the "Claude suy luận" warning.
- When done, rebuild the page as in step 7.
