# Real-issue evaluation, full pipeline: results

Cases, answer key and scoring rules: `tests/real_issue_cases/`. The full-pipeline run
and its rules were added in commit 237a018, before this run. Script:
`scripts/run_real_issue_cli.sh`. Each case directory holds the `HANDOFF.md` that
`handoff scan` wrote and the console output (`console.log`). `run.txt` records each
invocation's commit and model.

This is the main result: it runs what a user runs (`handoff scan`: inputs → filters →
detector → drafter → writer). The earlier run in `docs/eval/real-issues-flash-lite/`
tested the drafter alone (`--hints none`, no filter, no detector).

## Result

**The checklist asked about 0 of the 6 real mismatches.** The reserve case (r07) was
also missed.

| Case | Issue | Result | Note |
|---|---|---|---|
| r01 | [OpenCTI connectors #8767](https://github.com/OpenCTI-Platform/connectors/issues/8767) | miss | The filter skipped the only file (`self.api_key = ...`, `"apiKey":`). `handoff scan` stopped: no scannable files. |
| r02 | [Donkey Development Kit #1884](https://github.com/Donkey-Development-Kit/donkey-development-kit/issues/1884) | miss | 2 items, neither about paging or row counts. |
| r03 | [cryptotrader #473](https://github.com/m0nklabs/cryptotrader/issues/473) | miss | 7 items, none about the symbol format. |
| r04 | [homeassistant-pge #221](https://github.com/ascasso/homeassistant-pge/issues/221) | miss | 2 items, none about which agreement is active. |
| r05 | [OWASP Nest #5799](https://github.com/OWASP/Nest/issues/5799) | miss | A-02 points at the skipped `None` on line 82, but asks about required fields and integrity errors, not "null means cleared, the old value is kept". |
| r06 | [memU #869](https://github.com/NevaMind-AI/memU/issues/869) | miss | The filter skipped `openai_sdk.py` (where G-1 is) and `backends/base.py` because of `api_key: str` parameters. 3 items on `backends/openai.py`, none about response order. |
| r07 (reserve) | [ColdGuard #59](https://github.com/Santhosh-zeta/ColdGuard/issues/59) | miss | 2 items, none about timezones. |

## Findings

1. **The filter skips the files Handoff most needs.** Its content rule treats any
   `api_key` followed by `=` or `:` as a secret. That matches ordinary code that
   passes a key in at run time, including Python type annotations (`api_key: str`).
   No real key was in any of these files. In 2 of 6 cases the file with the bug was
   skipped; in r01 nothing was left to scan. The filter is conservative by design
   (`handoff/filters.py` says it can skip harmless examples); this run shows the cost
   on real code that calls external APIs.
2. **Fewer items than the drafter alone.** The same model produced 19 items here
   (r01–r07) and 64 in the drafter-only run. The drafter-only run's two hits (r02,
   r06) did not appear. We did not test why; detector hints narrowing the drafter's
   attention is one possible reason, and the r06 filter skip is another.
3. **Questions follow the category wording.** In r05 the item framed null as a value
   that may be missing, the way `CLAUDE.md` defines the null category, instead of
   asking what null means to GitHub. This is an observation from one case, not a
   tested cause.

## How it was run and scored

- Model `gemini-3.5-flash-lite` (the default; the first invocation did not set
  `HANDOFF_MODEL`, the later two set it explicitly), commit 237a018, clean worktree.
- The script was run three times on the same directory. Cases that failed with 503
  (r02, r06) were rerun; finished cases were skipped. A rerun overwrites the failed
  case's `console.log`, so earlier 503 messages are not kept here.
- One person (x85432) scored every case against the written rules. Claude Code showed
  each case's items with a literal Chinese translation and recorded the answers; it
  did not propose verdicts. For r05 it compared A-02 side by side with the written
  rule when asked.
- Output items were not labelled valid_extra, noise or duplicate. No noise count is claimed.

## Limits

- Six cases, picked by search, one run each. This is not a rate.
- These projects are live code without mocks. Handoff is designed for code moving
  from mocks to a real system, so the detector found few boundaries.
- Scoring only checks whether the one known mismatch was asked about. Other items
  may still be useful questions; that was not evaluated.
- One scorer, no independent second scoring.
