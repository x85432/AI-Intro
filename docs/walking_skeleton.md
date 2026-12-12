# Walking skeleton worksheet

> TODO(team): say here how this worksheet was made. If the session on 2026-11-23 did not use the
> E3 worksheet, the course FAQ asks us to fill it in from memory and say so at the top, for
> example: "Filled in from memory on 2026-11-29; we did not use the worksheet during the session."
> If the E3 worksheet has different headings, copy them in and move the answers below.

- **Date:** 2026-11-23 (Mon)
- **Present:** TODO (all four? who typed?)
- **Code steward at the time:** 吳弘叡 (x85432)
- **Merged PR:** [#13 Skeleton/interface](https://github.com/x85432/AI-Intro/pull/13), merged 2026-11-23
- **Plan entry:** `DECISIONS.md` → "2026-11-23 — Plan to get the main task running"

## 1. One sentence: what does the tool do?

TODO: each person's sentence, written alone before reading them aloud.

| Who | Sentence |
|---|---|
| 吳弘叡 (x85432) | TODO |
| 鐘邦郡 (bonginn) | TODO |
| 鄧皓澤 (DanielTeng0811) | TODO |
| 方騏為 (Cactex) | TODO |

**Agreed sentence:** TODO. (For reference, the README says: "A Python-focused CLI that scans a
project before integration and drafts a `HANDOFF.md` checklist for humans to review.")

## 2. The path from input to output, and who builds what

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

## 3. Build, then connect

What #13 put on `main`: `handoff/models.py` (the shared types), `handoff/fakes.py` (`FAKE_FILES`,
`FAKE_HITS`, `FAKE_RESULT`), one stub per piece that raises `NotImplementedError` with its owner's
name, the `fake` parameter on `drafter.draft` (the CLI's `--fake` flag was specified in
`cli.py`'s docstring, not yet wired), and `tests/test_contract.py`, which fails if a signature or
the fake data drifts from `models.py`.

What each person started that day:

| Piece | First PR | What happened next |
|---|---|---|
| ① | TODO (#23 was opened on 11/27) | #23, #26 open on 11/29 |
| ② | #14, opened 11/23 | closed; reopened as #28 (detector) and #27 (`stream_demo`) on 11/29 |
| ③ | #15, opened 11/23 | changes requested by Cactex (3 issues), fixed, merged 11/29 |
| ④ | TODO (#24 was opened on 11/28) | #24 open, changes requested by DanielTeng0811 |

**Did it run end to end during the session?** TODO(team). What git shows: after #13, `main`
contained only stubs (`cli.main` itself raised `NotImplementedError`), so no command could run yet. The first time
all pieces ran together was a temporary merge on 2026-11-29 (`docs/evaluation_report.md` §3.2).

## 4. Open the PR together; the steward reviews on screen

- PR: #13, opened and merged on 2026-11-23.
- Review: TODO(team): what was said on screen, and who explained which piece.
- What the PR record shows: bonginn approved #13 **without a comment**, and the PR's "AI involvement"
  section still had template placeholder text. Group 11 found the placeholder in the Week 12 peer
  review ([#19](https://github.com/x85432/AI-Intro/issues/19)). This is why we rewrote three rules in
  `AI_GUIDELINES.md` in #22: an approval now needs a comment on a specific line.

## 5. Team check

TODO(team): answer in your own words. Short and honest is fine.

- What worked?
- What was awkward?
- Who had the least chance to contribute, and why?
- What would we do differently next time?

## Biggest choice made (one line also goes into DECISIONS.md)

TODO(team): write the one-line `DECISIONS.md` entry yourselves (our `AI_GUIDELINES.md` §1 #8: no AI
for the reasoning in `DECISIONS.md`). Candidate facts: we faked ② and ③ with `handoff/fakes.py` and
`--fake` so that ④ could start without waiting; we agreed the shared types before anyone wrote a
piece.
