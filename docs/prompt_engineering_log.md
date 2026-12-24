# Prompt Engineering Log

Every prompt that produces code, tests, or documentation that ends up in the repo goes here
(see `AI_GUIDELINES.md`, Section 2). Each entry records the prompt, the model, and what we kept
versus changed. Add new entries at the bottom.

## Entry 1: Minimal `examples/stream_demo/`

- **Date:** 2026-11-23
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Sonnet 5.5
- **Prompt:**  “Can you help me implement it?”, after I provided the stream demo specification and `FAKE_FILES` as a reference. The request was to create minimal versions of `trend.py`, `simulator.py`, and `fixtures/readings.json` based on `FAKE_FILES` in `handoff/fakes.py`.
- **Output:** The three files listed above.
- **What I kept or changed:** Kept unchanged after reviewing the generated code.
- **Verification:** Ran `python simulator.py` and confirmed that it produced the expected `flat`, `rising`, and `falling` outputs.
- **Notes:** The AI also added a `print` statement and an `if __name__ == "__main__"` guard. `trend.py` and `fixtures/readings.json` were later replaced by the full version in Entry 3.

## Entry 2: Detector implementation and tests

- **Date:** 2026-11-23
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Sonnet 5.5
- **Prompt:** “Please implement it, and I will verify it. Is this part of PR 1?”. Before implementation, the AI proposed AST traversal, a text-matching fallback for syntax errors, and rules for six detection categories. I agreed to the approach.
- **Output:** The implementation in `handoff/detector.py` and 10 tests in `tests/test_detector.py`.
- **What I kept or changed:** Kept unchanged after reviewing the generated code.
- **Verification:** All 14 pytest tests passed, including the contract tests. Scanning `stream_demo` returned three hits: one fixture, one boundary, and one simulation. I also asked the AI to explain `detector.py` section by section and read through the implementation myself.
- **Known limitations:** `_is_stub` may flag ordinary functions that return constants. Data entering through function parameters is not detected.

## Entry 3: Full `stream_demo` with six planted assumptions and `expected.json`

- **Date:** 2026-11-23
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Sonnet 5.5
- **Prompt:** “Then please go ahead and do it first”, after I described the six assumptions to plant (batching, null, format, ordering, units, volume/interval) and the `expected.json` format from `docs/CP2_PLAN.md`. The request was to extend `examples/stream_demo/` so it contains all six assumptions, with no hint comments, plus an answer key.
- **Output:** A rewritten `examples/stream_demo/trend.py` (moving average over the last 5 readings), a new `examples/stream_demo/fixtures/readings.json` (13 readings with clearer trends), and `examples/stream_demo/expected.json` (6 entries: `id`, `category`, `file`, `line`, `assumption`, `real_env`).
- **What I kept or changed:** I read all generated files and kept the code. I made one change after generation: the AI had added an extra `basis` field to each `expected.json` entry. I had it removed, because that field is not in the agreed format and could break the prompt-test runner. G-1 is from Interview 2 and G-2 to G-6 are illustrative; this is stated in the PR description instead.
- **Verification:** Ran `python simulator.py` and saw `rising`, `flat` and `falling` outputs. Checked that every `line` in `expected.json` points to the intended line in `trend.py` and that every entry has exactly the six agreed fields.
- **Known limitations:** The assumptions are planted by the AI's design, so the same kind of tool may find them more easily than a real project's. Line numbers must be updated if `trend.py` changes.

## Entry 4: Inputs implementation and regression tests

- **Date:** 2026-11-27
- **Author:** Cactex
- **Tool and model:** GPT-6.1 Sol
- **Prompt:** Implement `handoff/inputs.py` and `tests/test_inputs.py` to collect, sort, and deduplicate text files, skip excluded directories and unsupported files, and report skipped files.
- **Output:** Implemented `inputs.collect()` and automated tests, supporting recursive file collection, UTF-8 decoding, path normalization, deduplication, and a 1 MiB file size limit.
- **What I kept or changed:** I retained the main implementation and set the file size limit to 1 MiB. After Daniel identified the ancestor directory exclusion issue, I used AI to fix the logic and add regression tests.
- **Verification:** All local tests passed, and `git diff --check` reported no issues. Regression tests verified correct project and virtual environment exclusions.
- **Known limitations:** Unusual directory layouts may require additional testing. Symbolic links are skipped, and file read failures are reported without stopping the scan. CLI integration is handled in a separate PR.

## Entry 5: `writer.write`, `writer.parse` and the `HANDOFF.md` format (#24)

- **Date:** 2026-11-24 to 2026-11-25; follow-up fix on 2026-11-29 (commit 33815ac)
- **Author:** x85432
- **Tool and model:** Claude Code, Opus 5.5
- **Prompt:** First a "grilling" session: Claude asked one design question at a time about the writer (file format, coverage table, evidence rules, whether the AI may mark an item verified), and I chose an answer to each. Ideas I added myself: evidence must follow rules, the AI may help find evidence, the coverage table says 「沒有處理」 instead of using a ⚠ symbol, and every term gets a definition. After the decisions were written down, the request was to implement `write` and `parse` according to them. On 2026-11-29, after DanielTeng0811's review of #24, the request was to make `write` refuse to overwrite an existing `HANDOFF.md` unless forced, and to add a failure-path test. (This is a summary, not the original wording.)
- **Output:** `handoff/writer.py` (`write`, `parse` and their helpers), `tests/test_writer.py`, drafts of the five 2026-11-24 entries in `DECISIONS.md`, edits to `handoff/README.md`, and a draft of the #24 description. On 2026-11-29: the `force` parameter of `writer.write`, the refusal message that counts marked items, and four tests (refusal, refusal when the existing file is not a HANDOFF.md, `force=True`, failed `os.replace`). On 2026-12-02: a test that a write failing halfway keeps the original file.
- **What I kept or changed:** After generating a `HANDOFF.md` from `FAKE_RESULT`, I removed the open question at the end (nobody answers a question with no specific subject; a receiver who knows another pitfall can add an `H-` item), and moved the template for hand-added items from every `HANDOFF.md` to `handoff/README.md` (rarely needed; the file went from 123 to 105 lines). I changed the tests to check both. DanielTeng0811's review asked me to rewrite the five `DECISIONS.md` entries in my own words (`AI_GUIDELINES.md` §1 #8). I did that on 2026-12-02 in a second grilling session: Claude asked one question at a time and I answered; Claude only put my answers into the What / Why / Alternative format and wrote the factual What lines from the code. Three passages are Claude's summaries of my earlier answers, which I read and accepted: the two last "Alternative rejected" reasons in the 2026-12-02 entry and the reasons for dropping the three fields in the interface-change entry. In that session I also changed two decisions: drop the terminal confirmation for `verified` and require evidence others can reproduce (new entry, 2026-12-02), and not add `evidence_type`, `marked_by` and `marked_at` at all. The #24 description is still Claude's draft; I will rewrite it. The 2026-11-29 fix (33815ac) and the half-write test (c23a5d4, 2026-12-02) were also written with Claude Code; I read them, ran the tests and kept them as generated.
- **Verification:** `pytest` on `x85432-test`: 45 passed (2026-11-29). A `write` → `parse` round trip on `FAKE_RESULT` returns the same 3 items. With #26 (CLI) and #28 (detector) merged into a temporary copy, a second `scan` is refused with the number of items already marked, and `--force` overwrites.
- **Known limitations:** `mark` is on a separate branch (#31). It keeps the evidence type at the front of the evidence text and leaves who marked an item and when to git (decided 2026-12-02). The 2026-12-02 rule for `verified` is not in the code yet: #31 still asks for the terminal confirmation.

## Entry 6: Detector fix for `requests.patch` and import aliases (#28 review)

- **Date:** 2026-12-12
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Sonnet 5.5
- **Prompt:** 「我要改」 (“I want to fix it”), in response to x85432's two inline review comments on #28: `requests.patch(url)` was labelled both boundary and mock, and `from requests import get` followed by `get(url)` was not detected. The request was to fix both in `handoff/detector.py`.
- **Output:** In `handoff/detector.py`: the boundary and mock checks became `if … elif`, so a call already labelled boundary is not labelled mock; new helpers `_import_aliases` and `_resolve_name` map an imported name back to its full name before matching.
- **What I kept or changed:** I kept the generated code. I wrote and added two tests myself: `test_requests_patch_is_boundary_not_mock` and `test_requests_get_from_import_is_boundary`. Both compare the whole result set with `==` instead of `in`, so the first one fails if an extra `mock` hit appears. The AI did not write these tests.
- **Verification:** The two new tests fail on the old detector and pass on the fixed one. All 47 tests pass. I also tried `from requests import get as g`, `import requests as r` and `from unittest.mock import patch` by hand: aliases are found, and a real `patch` is still labelled mock.
- **Known limitations:** Re-assigning a name (`g = requests.get`) is still not resolved. Aliases are collected for the whole file without regard to scope.

## Entry 7: `writer.mark` (CP2 version)

- **Date:** 2026-11-28; merge fix on 2026-12-02
- **Author:** x85432
- **Tool and model:** Claude Code, Opus 5.5
- **Prompt:** (Summary, not the original wording.) Implement `writer.mark` according to the two 2026-11-24 entries in `DECISIONS.md` (the evidence rules, and the AI never marks an item verified), in four layers: check the arguments and find the item, apply the evidence rules, rewrite only that item and the status counts, and ask a person to confirm before `verified`. On 2026-12-02: redo the merge of `x85432-test` into this branch and keep both sides.
- **Output:** `writer.mark` and its helpers in `handoff/writer.py`, and 14 tests in `tests/test_writer.py`. On 2026-12-02: the conflict resolution in the same two files.
- **What I kept or changed:** My first merge of `x85432-test` kept only that side of both conflicts, so `_status_line` and all 14 `mark` tests were lost and 11 tests failed. Claude redid the merge in a copy, keeping both sides; after 71 tests passed I amended the merge commit.
- **Verification:** `pytest`: 71 passed on this branch (2026-12-02). In a temporary merge with #26 (CLI), `python -m handoff mark A-01 mismatch --evidence "..." --type inspect_sample` updated the item and the status counts, and marking `verified` without an interactive terminal was refused.
- **Known limitations:** The evidence type is kept at the front of the evidence text, and who marked an item and when are not recorded, until the `models.py` change proposed in `DECISIONS.md` (2026-11-24) is agreed.

## Entry 8: `mark` drops the terminal confirmation (#31)

- **Date:** 2026-12-12
- **Author:** x85432
- **Tool and model:** Claude Code, Sonnet 5.5
- **Prompt:** (Summary, not the original wording.) Change `writer.mark` in #31 to follow the 2026-12-02 entry in `DECISIONS.md`: remove the terminal check and the `[y/N]` confirmation for `verified`, and accept `verified` only with `run_check` or `inspect_sample` evidence, or `ask_owner` evidence that includes a link. Replace the tests of the old confirmation. Then add the rule for marking `verified` to `AI_GUIDELINES.md` as Section 1 #9 with a revision-history entry. I asked which cases of the link rule were worth a test of my own; I chose a bare link is accepted. While checking edge cases I found that an upper-case scheme (`HTTPS://…`) was refused, and asked for a test of that too.
- **Output:** `handoff/writer.py` (removed `_interactive`, `_confirm_verified` and `import sys`; added `LINK_RE` (case-insensitive) and the link check; two lines in the appendix; the `mark` docstring), `tests/test_writer.py` (the three confirmation tests replaced by five new tests, plus `test_mark_verified_ask_owner_accepts_a_bare_link` and `test_mark_verified_ask_owner_accepts_a_link_with_an_upper_case_scheme`), `AI_GUIDELINES.md` (Section 1 #9 and the 2026-12-02 revision entry). Commits 3f14c7b, 5693026 and 49276df; the upper-case scheme fix is in the commit after them.
- **What I kept or changed:** I read the diff and kept the code, the other five new tests and the `AI_GUIDELINES.md` text as generated. I made two decisions. The bare-link test: I decided that a link alone is enough for `ask_owner` evidence, so the test pins that behaviour down. The reason is the one in `DECISIONS.md` (2026-12-02): the program checks that a link is there, not what is behind it, and PR review covers the rest. The upper-case test: the scheme of a URL is not case sensitive, so a real link must not be refused. I asked for the test first; it failed on 2 cases (`HTTPS://…` and `Http://…`), and then Claude added `re.IGNORECASE` to `LINK_RE`. Claude also wrote the comment above that test; it is a summary of that entry.
- **Verification:** `pytest` on this branch: 71 passed (71 before the change; the upper-case test failed before the fix and passed after). In a temporary local merge with #24, #26, #28, #29 and this branch: 307 passed (re-run after the upper-case fix, with the uncommitted files copied in). With `python -m handoff scan examples/stream_demo --fake` and `python -m handoff mark` on that merge: `verified` + `ask_owner` without a link is refused with a message asking for a link; the same with only a link is accepted; the same with an upper-case `HTTPS://` link and a description is accepted; a description with a link that has no scheme is refused; `verified` without `--type` is refused; `verified` with the evidence `LGTM` is refused; `verified` + `run_check` with a command and result is accepted. The status line ended as `uncertain 0｜verified 3｜mismatch 0`, and a second `scan` was refused because 3/3 items were already marked. These runs used `--fake`; no real LLM call was made.
- **Known limitations:** The link check only looks for `http://` or `https://` (any case) in the text, so a link without a scheme, like `discord.com/channels/1/2/3`, is refused even though it is a real link. It does not look at what is behind the link. "A screenshot cannot mark an item `verified`" is written in the appendix only; the program cannot check it. The code cannot tell a person from an AI, so "the AI never marks `verified`" is checked by the reviewer in the diff (`AI_GUIDELINES.md` Section 1 #9). The `AI_GUIDELINES.md` text and the comment above the new test were drafted by Claude.

## Entry 9: PR template checks (#21)

- **Date:** 2026-11-25 (commit e884c96); this entry was added on 2026-12-12 after bonginn's review of #21
- **Author:** x85432
- **Tool and model:** Claude Code, Opus 5.5
- **Prompt:** 「根據 finding 4，我們應該要修改什麼東西？」 (“Based on finding 4, what should we change?”). Finding 4 is from Group 11's review: #13 was merged with placeholder text still in its description (issue #19).
- **Output:** Edits to `.github/pull_request_template.md`: a "Prompt log entry" line, a checkbox for leftover placeholder text, a hint under "What I changed afterwards", and a note that an approval needs a comment on a specific file or line. Claude also fixed the formatting of the #21 description from my draft.
- **What I kept or changed:** Nothing changed. I read the diff and it covers what finding 4 asks for.
- **Verification:** Read the diff. No tests: the change is only the PR template.
- **Known limitations:** GitHub does not enforce any of these checks; the author and the steward have to follow them.

## Entry 10: CLI pipeline and `--force` forwarding (#26)

- **Date:** 2026-11-28 to 2026-11-29 (commit b1697fb); integration tests added on 2026-12-12
- **Author:** Cactex
- **Tool and model:** GPT-6.1 Sol (initial implementation), OpenAI Codex (GPT-6, CLI split), Claude Opus 5.5 (integration tests).
- **Prompt:** Implement `scan` and `mark` in `handoff/cli.py` following plan §1.1. Run the pipeline in the specified order, report read/skipped files, forward `--force`, and add regression tests. For the split, build on the Inputs branch, preserve local changes, and publish only with my approval.
- **Output:** `handoff/cli.py` and `tests/test_cli.py` (56 tests). Added two real-writer integration tests covering overwrite refusal and `--force` overwrite.
- **What I kept or changed:**
  - Kept the original pipeline design and `--spec` restriction.
  - Read and kept the generated integration tests.
- **Verification:** Initial: 88 passed, 2 skipped. After merging `main`: 290 passed, 2 skipped. `git diff --check` passed. Removing `force=args.force` causes the integration test to fail.
- **Known limitations:** No full pipeline test with a real LLM. `--spec` still requires `--fake`. Three encoding-related test failures without `-X utf8` are pre-existing issues on `main` (Windows cp950).

## Entry 11: Bring `writer.mark` into `main` (#31 was merged into `x85432-test`)

- **Date:** 2026-12-14
- **Author:** x85432
- **Tool and model:** Claude Code (Claude Sonnet 5.5).
- **Prompt:** Check whether `main` runs from scan to mark on a fresh clone; if `mark` is missing, open a PR that brings it into `main` and update the README status.
- **Output:** Merge of `origin/x85432-test` into a branch cut from `main`, resolution of the one conflict in this log, and a rewritten status block in `README.md`.
- **What I kept or changed:**
  - Kept both sides of the log conflict and renumbered the entries 1 to 10 in order (the AI had left them as 9, 10, 7, 8).
  - The README status says what was not re-run (the real Gemini drafter, no outside author and receiver yet) instead of a plain "works".
- **Verification:** On a fresh clone, `pytest` gives 317 passed. `scan examples/stream_demo --fake` wrote 3 items. `mark` refused `verified` with evidence `LGTM`, and accepted `mismatch` with `inspect_sample` and `verified` with `ask_owner` plus a link. No real LLM call was made.
- **Known limitations:** The real Gemini path was not run (no API key). The tests in `tests/test_cli.py` replace `writer.mark` with a fake, so they would not have caught the missing `mark` on `main`; a test that runs the real `mark` through the CLI is still to be added.

## Entry 12: `stream_demo` divide-by-zero fix (#27 review)

- **Date:** 2026-12-22
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Opus 5.6
- **Prompt:** 「幫我修」 (“Fix it for me”), for the problem x85432 raised on #27: `minutes` can be 0 in `trend.py`.
- **Output:** A guard in `examples/stream_demo/trend.py` that returns `flat` when two records share a timestamp, and `tests/test_stream_demo.py` with one test (a second was added after review). Claude also wrote this entry, the commit and the first version of the PR description, at my request.
- **What I kept or changed:** I kept the fix. I added a second test with my own numbers (18, 0, -18), because the first test only covered a rising temperature. Claude suggested testing a fall and wrote the code from my numbers.
- **Verification:** The new test fails with `ZeroDivisionError` on the old code and passes on the fixed code. All 319 tests pass. The demo output is unchanged, and every `line` in `expected.json` still points to the intended line.
- **Known limitations:** Only equal timestamps are handled. Records that arrive in reverse order still give a negative interval; that is planted assumption G-4 and is left in on purpose.

## Entry 13: Fill the gaps in the CP2 documents (Entry 12 is in #34)

- **Date:** 2026-12-24
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Opus 5.6
- **Prompt:** 「我是希望可以把文件都補一補，被扣分的也把它補齊」 (“I want to fill in the documents, including the parts we lost points on”), with the CP2 feedback.
- **Output:** Edits to `DECISIONS.md`, `README.md`, `docs/evaluation_report.md`, `docs/design_rationale.md`, `docs/merge_day.md` and `docs/walking_skeleton.md`; `docs/eval/stream-demo-2026-12-16/`. The reasons in the new `DECISIONS.md` entries are taken from the PR descriptions; Claude did not add its own.
- **What I kept or changed:** My first sentence about the tool said 「前後端」. Claude suggested 「用假資料開發的人」 and 「接真實環境的人」, and I chose that, because the tool is useful for more than front end and back end. I confirmed that merge day was one online call, and I accepted Claude's drafts of the reflections.
- **Verification:** Fresh clone of `main` (3d6c44b): 317 tests passed, and `scan --fake` then `mark` worked. Tests, `scan --fake` and `mark` were also run at every merge commit on `main` to fill the merge-day table.
- **Known limitations:** The real Gemini drafter was not run on this date. Facts that only the team knows are still marked TODO.

## Entry 14: Draft the CP3 report and score the final prompt run

- **Date:** 2026-12-24
- **Author:** DanielTeng0811
- **Tool and model:** Claude Code, Opus 5.6
- **Prompt:** 「報告可以先做嗎」 (“Can we do the report first?”), 「我想要你用latex寫」 (“I want you to write it in LaTeX”), and 「好就用這個」 (“OK, use this one”) to Claude's offer to draft scores for the 15 December run, for me or 鐘邦郡 to check.
- **Output:** `report/Group23_CP3_report.tex`, the PDF built from it, and `docs/eval/final_prompt_scoring_draft.md`. Claude drafted every section of the report from the repository.
- **What I kept or changed:** I asked for narrower margins and a different style, because the first version looked like our poster. I supplied who made the web interface, the video and the poster, and what felt tedious. I had the request for a comment from each member removed, because the assignment does not ask for it. I read the scoring draft and accepted it without changes. Claude first left the user test in #35 out of the report, because an earlier version of its record said it was an AI rehearsal; I confirmed that the receiver was a real person, and it was added with its limits.
- **Verification:** The report compiles. The system prompt saved in the 15 December run was compared with `CLAUDE.md` on `main` and is identical.
- **Known limitations:** The scores were drafted by an AI and accepted by one person. The report still has red blanks for the demoed commit, the video, the final test run and the contributor graph.
