# Real-issue evaluation: results

Cases, answer key and scoring rules: `tests/real_issue_cases/` (committed in
72075fe and 743e9eb, before this run). Run settings and outputs: `run.json` and one
JSON file per case in this directory. Scores: the first table of `review.md`.

## Result

**The drafter alone flagged 2 of 6 real bugs** in the pre-fix code. The reserve case
(r07) was also missed.

This run used `--hints none`: no filter and no detector, so it is not the full
`handoff scan` pipeline. The full-pipeline result is in
`docs/eval/real-issues-cli-flash-lite/RESULTS.md` (0 of 6).

| Case | Issue | Result | Item |
|---|---|---|---|
| r01 | [OpenCTI connectors #8767](https://github.com/OpenCTI-Platform/connectors/issues/8767): API announces more products than it returns | miss | |
| r02 | [Donkey Development Kit #1884](https://github.com/Donkey-Development-Kit/donkey-development-kit/issues/1884): one read does not return every instance | hit | A-10, A-04 |
| r03 | [cryptotrader #473](https://github.com/m0nklabs/cryptotrader/issues/473): some markets need a different symbol format | miss | |
| r04 | [homeassistant-pge #221](https://github.com/ascasso/homeassistant-pge/issues/221): the first service agreement may be stopped | miss | |
| r05 | [OWASP Nest #5799](https://github.com/OWASP/Nest/issues/5799): null means the due date was removed | miss | |
| r06 | [memU #869](https://github.com/NevaMind-AI/memU/issues/869): embeddings may come back in a different order | hit | A-05 |
| r07 (reserve) | [ColdGuard #59](https://github.com/Santhosh-zeta/ColdGuard/issues/59): naive timestamps use the machine's timezone | miss | |

The two hits are general patterns (paging, response order). The four misses need
knowledge of how one specific external system behaves: a symbol format, which
agreement is active, what null means, how many rows a page really holds. On the
synthetic development set the revised prompt found 8 of 9 (`docs/eval/comparison_draft.md`);
these real cases are much harder for it.

## How it was run and scored

- Model `gemini-3.5-flash-lite`, temperature 0, `--hints none`, commit 743e9eb.
  `dirty_worktree` is true because of untracked local files unrelated to the run.
- r03 returned 503 twice and completed on the third attempt (`--resume --retry-errors`);
  the failed attempts are kept in `r03_bitfinex_ws.json`.
- One person (x85432) scored every case against the written rules. Claude Code
  showed each case's items with a literal Chinese translation and recorded the
  answers; it did not propose verdicts. For r05 the first answer was hit and was
  changed to miss after comparing A-02 with the written rule (its impact is wrong
  values saved, not the old value kept).
- **The second table of `review.md` (each output item: valid_extra, noise or
  duplicate) was not reviewed.** No noise count is claimed.

## Limits

- Six cases, picked by search, one run each. This is not a rate.
- Each case gave the tool only the file with the bug, which is easier than a real scan.
- One scorer, no independent second scoring.
- No plain-prompt comparison group on these cases.
