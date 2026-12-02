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

## Entry 4: `writer.write`, `writer.parse` and the `HANDOFF.md` format (#24)

- **Date:** 2026-11-24 to 2026-11-25; follow-up fix on 2026-11-29 (commit 33815ac)
- **Author:** x85432
- **Tool and model:** Claude Code, Opus 5.5
- **Prompt:** First a "grilling" session: Claude asked one design question at a time about the writer (file format, coverage table, evidence rules, whether the AI may mark an item verified), and I chose an answer to each. Ideas I added myself: evidence must follow rules, the AI may help find evidence, the coverage table says 「沒有處理」 instead of using a ⚠ symbol, and every term gets a definition. After the decisions were written down, the request was to implement `write` and `parse` according to them. On 2026-11-29, after DanielTeng0811's review of #24, the request was to make `write` refuse to overwrite an existing `HANDOFF.md` unless forced, and to add a failure-path test. (This is a summary, not the original wording.)
- **Output:** `handoff/writer.py` (`write`, `parse` and their helpers), `tests/test_writer.py`, drafts of the five 2026-11-24 entries in `DECISIONS.md`, edits to `handoff/README.md`, and a draft of the #24 description. On 2026-11-29: the `force` parameter of `writer.write`, the refusal message that counts marked items, and four tests (refusal, refusal when the existing file is not a HANDOFF.md, `force=True`, failed `os.replace`). On 2026-12-02: a test that a write failing halfway keeps the original file.
- **What I kept or changed:** After generating a `HANDOFF.md` from `FAKE_RESULT`, I removed the open question at the end (nobody answers a question with no specific subject; a receiver who knows another pitfall can add an `H-` item), and moved the template for hand-added items from every `HANDOFF.md` to `handoff/README.md` (rarely needed; the file went from 123 to 105 lines). I changed the tests to check both. The five `DECISIONS.md` entries and the #24 description are still Claude's drafts; DanielTeng0811's review asks me to rewrite them in my own words (`AI_GUIDELINES.md` §1 #8), and that is not done yet. The 2026-11-29 fix (33815ac) and the half-write test (c23a5d4, 2026-12-02) were also written with Claude Code; I read them, ran the tests and kept them as generated.
- **Verification:** `pytest` on `x85432-test`: 45 passed (2026-11-29). A `write` → `parse` round trip on `FAKE_RESULT` returns the same 3 items. With #26 (CLI) and #28 (detector) merged into a temporary copy, a second `scan` is refused with the number of items already marked, and `--force` overwrites.
- **Known limitations:** `mark` is on a separate branch. Until the interface change for `evidence_type`, `marked_by` and `marked_at` is agreed, `mark` keeps the evidence type at the front of the evidence text and does not record who marked an item or when.

## Entry 5: `writer.mark` (CP2 version)

- **Date:** 2026-11-28; merge fix on 2026-12-02
- **Author:** x85432
- **Tool and model:** Claude Code, Opus 5.5
- **Prompt:** (Summary, not the original wording.) Implement `writer.mark` according to the two 2026-11-24 entries in `DECISIONS.md` (the evidence rules, and the AI never marks an item verified), in four layers: check the arguments and find the item, apply the evidence rules, rewrite only that item and the status counts, and ask a person to confirm before `verified`. On 2026-12-02: redo the merge of `x85432-test` into this branch and keep both sides.
- **Output:** `writer.mark` and its helpers in `handoff/writer.py`, and 14 tests in `tests/test_writer.py`. On 2026-12-02: the conflict resolution in the same two files.
- **What I kept or changed:** My first merge of `x85432-test` kept only that side of both conflicts, so `_status_line` and all 14 `mark` tests were lost and 11 tests failed. Claude redid the merge in a copy, keeping both sides; after 71 tests passed I amended the merge commit.
- **Verification:** `pytest`: 71 passed on this branch (2026-12-02). In a temporary merge with #26 (CLI), `python -m handoff mark A-01 mismatch --evidence "..." --type inspect_sample` updated the item and the status counts, and marking `verified` without an interactive terminal was refused.
- **Known limitations:** The evidence type is kept at the front of the evidence text, and who marked an item and when are not recorded, until the `models.py` change proposed in `DECISIONS.md` (2026-11-24) is agreed.
