# Merge day worksheet

> Owner: 鄧皓澤 (DanielTeng0811), code steward for merge day. If the E3 worksheet has different
> headings, copy them in and move the answers below.

- **Date:** TODO (planned 2026-11-28; held on …)
- **Present:** TODO
- **Merge plan:** `DECISIONS.md` → TODO (link the entry; it must list every open branch and PR, the
  order and why, the conflicts we expect, PRs to close, and what "done" means today)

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

One row per merge, in the order we actually did them.

| # | PR | Driver | Conflicts and how we resolved them | Tests + app on `main` after merging |
|---|---|---|---|---|
| 1 | TODO | TODO | TODO | TODO |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | | |

## Fresh-clone test

- **Who** (not the steward): TODO
- **Followed only the README?** TODO
- **Result** (commands run, what failed, how long it took): TODO

## Outcome and team check

- **Outcome** (also written under the merge plan in `DECISIONS.md`): TODO
- **Left over → GitHub issues for Phase 3:** TODO
- **What went well / what was hard:** TODO
