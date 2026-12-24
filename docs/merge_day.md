# Merge day worksheet

> Owner: 鄧皓澤 (DanielTeng0811), code steward for merge day. If the E3 worksheet has different
> headings, copy them in and move the answers below.
>
> Filled in on 2026-12-24 from GitHub and git records, after the CP2 feedback. Merge day had not
> taken place by the CP2 deadline (2026-11-29). Lines marked TODO need the team's memory; we did not
> guess them. Times are Taiwan time.

- **Date:** planned for 2026-11-28; the merges happened on 2026-12-12, 22:44–23:50, two weeks late.
  #33 on 2026-12-14 finished the path
- **Present:** the team worked together in one online call. All four accounts merged or approved PRs
  that evening
- **Merge plan:** no plan was written in `DECISIONS.md` before the merges. The tables below record
  what we did, not what we planned

## Open PRs at the start (2026-11-29, from GitHub)

| PR | Branch | Author | Status before merge day |
|---|---|---|---|
| [#23](https://github.com/x85432/AI-Intro/pull/23) | `feature/cli-inputs` | Cactex | changes requested (DanielTeng0811) |
| [#26](https://github.com/x85432/AI-Intro/pull/26) | `feature/cli` | Cactex | no review yet; contains #23's commit |
| [#28](https://github.com/x85432/AI-Intro/pull/28) | `feature/detector` | DanielTeng0811 | no review yet |
| [#27](https://github.com/x85432/AI-Intro/pull/27) | `feature/stream-demo` | DanielTeng0811 | no review yet |
| [#24](https://github.com/x85432/AI-Intro/pull/24) | `x85432-test` | x85432 | changes requested (DanielTeng0811) |
| — | `feature/writer-mark` | x85432 | no PR yet (`writer.mark`, builds on #24) |
| [#25](https://github.com/x85432/AI-Intro/pull/25) | `feature/prompt-eval` | bonginn | no review yet |
| [#21](https://github.com/x85432/AI-Intro/pull/21) | `docs/pr-template-week12` | x85432 | changes requested (bonginn) |
| — | `filters.py` | Cactex | not started; `split_sensitive` is still a stub |

Known before we start (temporary merge on 2026-11-29): every branch conflicts in `DECISIONS.md`
(entries appended at the same place; keep both sides); `cli.py` passes `force=` to `writer.write`,
which does not accept it yet; `scan` cannot run until `filters.split_sensitive` exists. All 174
tests pass on the combined code.

## Merges

One row per merge, in the order we actually did them. "Driver" is the account that pressed merge.
Conflicts were resolved on the PR branch, before the merge into `main`; the files come from replaying
each branch merge with `git merge-tree`. The last column was measured on 2026-12-24 by checking out
each merge commit and running `pytest`, `scan --fake` and `mark`; it was not recorded on the day.

| # | Time | PR | Driver | Conflicting files | `main` after merging |
|---|---|---|---|---|---|
| 1 | 12/12 22:44 | #29 filters | bonginn | none | 204 passed; `scan` not implemented |
| 2 | 12/12 22:45 | #32 prompt-eval git fix | DanielTeng0811 | none | 209 passed; `scan` not implemented |
| 3 | 12/12 22:49 | #28 detector | x85432 | `docs/prompt_engineering_log.md` | 222 passed; `scan` not implemented |
| 4 | 12/12 22:53 | #24 writer | DanielTeng0811 | `DECISIONS.md`, `docs/prompt_engineering_log.md` | 234 passed; `scan` not implemented |
| 5 | 12/12 23:10 | #30 CP2 documents | Cactex | none | 234 passed; `scan` not implemented |
| 6 | 12/12 23:23 | #31 `mark` | DanielTeng0811 | `docs/prompt_engineering_log.md` | **merged into `x85432-test`, not `main`**, so `main` did not change |
| 7 | 12/12 23:24 | #21 PR template | bonginn | none | 234 passed; `scan` not implemented |
| 8 | 12/12 23:50 | #26 CLI | bonginn | `docs/prompt_engineering_log.md` | 292 passed; `scan --fake` works, `mark` raises `NotImplementedError` |
| 9 | 12/14 16:25 | #33 brings #31 into `main` | DanielTeng0811 | `docs/prompt_engineering_log.md` | 317 passed; `scan --fake` → `mark` works |

#23 and #25 were merged earlier, on 2026-12-02. In #33 both sides of the log conflict were kept and
the entries renumbered (`docs/prompt_engineering_log.md`, Entry 11). In #31 the first conflict
resolution kept only one side and lost `_status_line` and the `mark` tests; it was redone keeping both
(PR #31 description).

## Fresh-clone test

- **On merge day:** no record of a fresh-clone test. If there had been one, it would have shown that
  `mark` was missing on `main`.
- **2026-12-14:** x85432 ran a fresh clone for #33: 317 tests passed, `scan --fake` and `mark` worked.
- **2026-12-24:** Claude Code, run by DanielTeng0811, used a fresh clone of `main` (3d6c44b) and the
  README's commands: 317 passed, `scan --fake` wrote 3 items, `mark` changed A-01 to `mismatch`.
  README step 2 (real Gemini) was not run, because no API key was set.
- **Still missing:** a run by a person who did not write the code.

## Outcome and team check

- **Outcome:** seven PRs reached `main` on 2026-12-12, but the scan-to-mark path only worked on `main`
  after #33 on 2026-12-14
- **Left over → GitHub issues for Phase 3:** #16, #17, #18 and #20 were opened on 2026-11-25 and are
  still open. From review: a test that runs the real `mark` through the CLI (#33), and the divide-by-zero
  in `stream_demo` (raised in #27, fixed in #34, merged on 2026-12-24)
- **What the record shows:** the full test suite passed after every merge and still did not reveal that
  `mark` was missing, because `tests/test_cli.py` replaces it with a fake. The wrong base branch on #31
  was only noticed two days later.
- **What went well:** we worked online together, so problems were solved on the spot. Seven PRs reached
  `main` in a little over an hour, and the tests passed after every merge.
- **What was hard:** PRs had piled up for almost two weeks. Everyone was adding to the prompt log, so it
  kept conflicting. #31 went to the wrong branch, and we only noticed two days later that `mark` did not
  work on `main`.

(Reflection drafted by Claude from the records above and confirmed by DanielTeng0811 on 2026-12-24.)
