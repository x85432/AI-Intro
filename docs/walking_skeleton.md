# Walking skeleton worksheet

> We did not fill in this worksheet during the session. The facts below were added afterwards from
> GitHub and git records (2026-11-29 and 2026-12-24). Where nothing was recorded,
> we say so; we did not guess.

- **Date:** 2026-11-23 (Mon)
- **Present:** All four of us took part (from DanielTeng0811, 2026-12-24). Git shows commits that day from
  x85432, bonginn and DanielTeng0811, and a review of #15 by Cactex at 23:06. Who typed was not recorded;
  x85432 committed the shared interface (#13)
- **Code steward at the time:** 吳弘叡 (x85432)
- **Merged PR:** [#13 Skeleton/interface](https://github.com/x85432/AI-Intro/pull/13), merged 2026-11-23
- **Plan entry:** `DECISIONS.md` → "2026-11-23 — Plan to get the main task running"

## 1. The path from input to output, and who builds what

```
paths → ① collect + filter → ② detect → ③ draft (LLM) → ④ write HANDOFF.md
```

| # | Piece | Receives | Returns | Owner |
|---|---|---|---|---|
| ① | `inputs.collect`, `filters.split_sensitive` | paths from the user | `list[SourceFile]` (secret-looking files skipped) | 方騏為 (Cactex) |
| ② | `detector.detect` | `list[SourceFile]` | `list[MockHit]` | 鄧皓澤 (DanielTeng0811) |
| ③ | `drafter.draft` | files + hits (+ optional spec) | `DraftResult` (items + coverage table) | 鐘邦郡 (bonginn) |
| ④ | `writer.write` / `writer.parse` | `DraftResult` | `HANDOFF.md` | 吳弘叡 (x85432) |

The shared types are in `handoff/models.py`. **"It runs"** was defined as: on our sample project,
one command produces a `HANDOFF.md` with at least one item; ② and ③ may be faked.

## 2. Build, then connect

What #13 put on `main`: `handoff/models.py` (the shared types), `handoff/fakes.py` (`FAKE_FILES`,
`FAKE_HITS`, `FAKE_RESULT`), one stub per piece that raises `NotImplementedError` with its owner's
name, the `fake` parameter on `drafter.draft` (the CLI's `--fake` flag was specified in
`cli.py`'s docstring, not yet wired), and `tests/test_contract.py`, which fails if a signature or
the fake data drifts from `models.py`.

What each person started that day:

| Piece | First PR | What happened next |
|---|---|---|
| ① | #23, opened 11/27; no commit for this piece on 11/23 | #23 merged 12/02, #26 merged 12/12 |
| ② | #14, opened 11/23 | closed; reopened as #28 (detector) and #27 (`stream_demo`) on 11/29 |
| ③ | #15, opened 11/23 | changes requested by Cactex (3 issues), fixed, merged 11/29 |
| ④ | #24, opened 11/28; x85432 wrote the shared interface (#13) on 11/23 | changes requested by DanielTeng0811, fixed, merged 12/12 |

**Did it run end to end during the session?** No. What git shows: after #13, `main`
contained only stubs (`cli.main` itself raised `NotImplementedError`), so no command could run yet. The first time
all pieces ran together was a temporary merge on 2026-11-29 (`docs/evaluation_report.md` §3.2). On `main`, scan to mark first
worked on 2026-12-14 (`docs/merge_day.md`).

## 3. Open the PR together; the steward reviews on screen

- PR: #13, opened and merged on 2026-11-23.
- Review: what was said on screen was not recorded. #13 was opened at 11:40 and merged at 11:42 (Taiwan time).
  Its description asked for comments before that evening's session and planned to merge after it, so the
  merge came before the discussion it asked for.
- What the PR record shows: bonginn approved #13 **without a comment**, and the PR's "AI involvement"
  section still had template placeholder text. Group 11 found the placeholder in the Week 12 peer
  review ([#19](https://github.com/x85432/AI-Intro/issues/19)). This is why we rewrote three rules in
  `AI_GUIDELINES.md` in #22: an approval now needs a comment on a specific line.

## 4. Team check

Drafted by Claude from the git record and confirmed by DanielTeng0811 on 2026-12-24. The other members have
not added their view yet.

- What worked? We agreed the shared formats and fake data first, so four people could build separately.
- What was awkward? That day we only had the structure. No command ran yet, and the path first worked from
  start to end on `main` on 12/14.
- Who had the least chance to contribute, and why? No one stood out: everyone took part (DanielTeng0811's view).
- What would we do differently next time? Make `main` run from start to end in the first week, and add
  features after that.

## Biggest choice made (one line also goes into DECISIONS.md)

We fixed the shared data formats in code before anyone wrote a piece. The reason, as x85432 wrote it in
[#13](https://github.com/x85432/AI-Intro/pull/13): "If each person invents their own formats, the pieces will
only break when we connect them, which is the same hidden-assumption problem our tool is about." The rejected
alternatives were agreeing on formats only in prose, or one person building the whole pipeline first.
