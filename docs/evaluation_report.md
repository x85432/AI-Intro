# Interim evaluation report (CP2)

Group 23 · 2026-11-29 · Owner: 吳弘叡 (x85432). Prompt results from 鐘邦郡 (bonginn),
user testing from 方騏為 (Cactex).

This is an interim report. It summarises the evidence we have on 2026-11-29 and lists what we
have **not** tested. Most of our evidence is about the pieces of the tool. We have no evidence
yet that `HANDOFF.md` makes a real handoff faster or safer.

> TODO(x85432): after merge day, re-run the commands in §3 on `main` and update the numbers.
> Every number below comes from a branch or PR that was still open on 2026-11-29 unless it says
> otherwise.

## 1. What we want to know

| # | Question | How we answer it | Status |
|---|---|---|---|
| Q1 | Can someone outside the team use the tool, and does the checklist help them notice assumptions? | Two user-testing sessions (§4) | TODO(team): fill in §4 |
| Q2 | Does the drafter find the assumptions we planted, without too much noise? | Prompt test suite: 10 cases with an answer key, one revision cycle | Done once (§2) |
| Q3 | Does the pipeline run from input to `HANDOFF.md`, and does `mark` record evidence correctly? | Unit tests, contract tests, an end-to-end run on `examples/stream_demo` | Partly (§3) |
| Q4 | Does a reviewed `HANDOFF.md` reduce the effort of a real handoff? | The CP1 study: 4 external participants, 2 with code + README, 2 with code + README + `HANDOFF.md` | Not started (Phase 3) |

## 2. Q2: Prompt test suite

Source: PR #25 (`tests/prompt_cases/`, `docs/prompt_revisions.md`,
`docs/eval/comparison_draft.md`).

Setup: 10 cases (7 typical categories, a project with no mocks, a pure function as a negative
control, and a prompt-injection comment). Model `gemini-3.5-flash-lite`, temperature 0. The two
runs differ only in the system prompt (`CLAUDE.md`).

| Measure | Baseline prompt | Revised prompt |
|---|---:|---:|
| Expected findings hit / missed / disputed (of 9) | 6 / 2 / 1 | 8 / 0 / 1 |
| Negative control (pure function, expect no items) | Pass | Pass |
| Items emitted | 25 | 30 |
| Items judged noise (unsupported core claim) | 1 | 3 |
| Coverage cells dropped (no linked item) | 3 | 0 |
| Cases answering in English instead of Traditional Chinese | 1 | 9 |

What this shows:
- The revision fixed the two misses it targeted: case 01 (one record vs. a batch, the Interview 2
  failure) and case 10 (a null value).
- It also made things worse: noise went from 1 to 3 items, and 9 of 9 cases now answer in English.
- The injection case did not follow the instruction hidden in the comment, in either run. This is
  one test, not a guarantee.

Limits:
- The scores were drafted by an AI and accepted by bonginn. No second person scored them.
- One run per prompt, so we do not know how much the results vary between runs.
- The 10 cases are the set we tuned the prompt on. We have no held-out case yet.
- The prompt suite calls the drafter directly. It does not go through `scan`.

## 3. Q3: Does the pipeline run?

### 3.1 Tests

On 2026-11-29 we merged every open branch (#23, #24 + `feature/writer-mark`, #25, #26, #27, #28)
into a temporary copy of `main` and ran `pytest`: **174 passed, 0 failed**.

| Test file | Tests | Owner |
|---|---:|---|
| `tests/test_cli.py` | 56 | Cactex |
| `tests/test_inputs.py` | 30 | Cactex |
| `tests/test_writer.py` | 32 | x85432 |
| `tests/test_drafter.py` | 30 | bonginn |
| `tests/test_prompt_eval.py` | 11 | bonginn |
| `tests/test_detector.py` | 11 | DanielTeng0811 |
| `tests/test_contract.py` | 4 | x85432 |

The drafter tests use a fake model client. None of these tests call the real LLM.

### 3.2 End-to-end run on `examples/stream_demo`

Command: `python -m handoff scan examples/stream_demo --fake -o HANDOFF.md`, then
`python -m handoff mark A-01 mismatch --evidence "..." --type inspect_sample`.

Result on the temporary merge: the run **failed** at two points where the pieces do not fit yet.

1. `filters.split_sensitive` is still a stub that raises `NotImplementedError`. The CLI calls it on
   every scan, including `--fake`.
2. `cli.py` (#26) calls `writer.write(..., force=...)`, but `writer.write` (#24) has no `force`
   parameter, so the scan stops with a `TypeError`. This is the interface change proposed in
   `DECISIONS.md` on 2026-11-24 that was never agreed.

Update (2026-12-12): both causes are fixed on `main`, the filter in #29 and the `force` parameter
in #24. We have not repeated this run on `main`, because the CLI (#26) is not merged yet.

With both worked around by hand, the run wrote a 3-item `HANDOFF.md` (coverage table, items,
appendix) and `mark` changed one item to `mismatch` with its evidence. Marking an item `verified`
from a non-interactive shell was refused with a clear message, as designed at that time (the terminal
confirmation was dropped on 2026-12-02, see `DECISIONS.md`). Two problems showed up:

- Running `scan` a second time **silently overwrote** the existing `HANDOFF.md`. `DECISIONS.md`
  (2026-11-24) says it must refuse unless `--force` is given; DanielTeng0811 raised the same point
  in his review of #24. Commit 33815ac on `x85432-test` ("refuse to overwrite an existing
  HANDOFF.md unless forced") adds the `force` parameter and should fix this and problem 2 above;
  re-check after merge day.
- The fake drafter always returns the same 3 items, so this run says nothing about item quality.

So the format and `mark` work on fake data. The real drafter has not run through `scan` yet.

> TODO(merge day): repeat this run on `main` without workarounds, and record the result here
> and in `docs/merge_day.md`.

### 3.3 Detector on `stream_demo`

The detector finds 3 hints: the fixture `fixtures/readings.json`, the `json.load` in
`simulator.py:8` and the replay loop in `simulator.py:10`. It finds nothing in `trend.py`, where
all six planted assumptions are. The data enters `trend.py` as a function parameter, which the
detector does not look for (a limitation Daniel recorded in the prompt log). This fits our design
(the drafter reads the full files and the hints are optional), but it means the detector adds
little on this example.

## 4. Q1: User testing

Details, one row per participant, are in `docs/design_rationale.md` §6.

> TODO(team): summarise here in 3–5 lines: how many sessions and people, what they tried, the
> two or three most important things we saw, and what we have not tested with users yet.

| | Session 1 | Session 2 |
|---|---|---|
| Date | Early November 2026 (exact date not recorded) | 2026-11-24 |
| Participant (outside the team) | P2, a team member's internship colleague (LLM acceleration), as author | P1, a senior student in a team member's lab, as receiver |
| What they tried | Our process done by hand (the tool was not built yet) on his work with a pre-release driver SDK, before asking his mentor | The tool on a real lab project, with a spec written from its existing handoff document (our answer key), then `mark` |
| What was useful | A good step-by-step way to find hidden problems; expects more confidence when asking his mentor | Removes some of the mismatch between the two sides |
| Where they got stuck | Sometimes did not know the next step; putting files in by hand was troublesome | Did not know how to answer the questions; `mark` felt cumbersome |
| What we changed | The step-by-step flow diagram in `docs/CP2_PLAN.md` §1 (drawn 2026-11-23) | Plan a UI for `mark` in Phase 3 (not in CP2) |

Across both sessions: both participants found the idea useful, both got stuck on what to do next,
and both found the workflow cumbersome. Limits: two people, one each; session 1 did not use the
software; session 2's spec contained the answers. These are early observations only.

## 5. What we have not tested

| Gap | Why it matters | Plan |
|---|---|---|
| The real LLM through `scan` on `stream_demo` | Q2 used the drafter alone; nobody has seen a real `HANDOFF.md` yet | First thing after merge day (bonginn) |
| A held-out example project | We tuned the prompt on all 10 cases; CP2_PLAN asked for 3 example projects with 1 kept back, and only `stream_demo` exists | Phase 3 (DanielTeng0811) |
| `stream_demo` as a test leaks its answer key | Scanning the folder also reads `expected.json`, which contains the planted assumptions and the real environment. A real run would send the answers to the model | Move `expected.json` out of the scanned folder, or scan only `trend.py` and `simulator.py` |
| Secret filtering in a full scan | Implemented with unit tests in #29 (merged 2026-12-12), but not yet run through `scan` on `main`. `--spec` files are not checked, so `--spec` is refused without `--fake` (#26) | Cactex, before any test with real code |
| Repeated runs and an independent scorer | One run per prompt, scored by AI and accepted by its author | Phase 3 |
| Output language | The revised prompt answers in English in 9 of 9 cases | Next prompt revision |
| A real receiving engineer | P1 played the receiver in session 2. TODO(team): say whether P1 actually received that project in real life; if not, we still have no one who did a real handoff from the receiving side (same gap as CP1) | Phase 3 |
| Rescanning a changed project | CP1's workflow flags changed items on rescan; we only refuse to overwrite an existing `HANDOFF.md` | Phase 3 |
| Non-Python input and large projects | Only small Python files have been scanned | Phase 3 |
| Q4, the comparative study | This is the main claim of the project and has no data yet | Phase 3: 4 participants, CP1 targets below |

CP1 targets for the study: at least 30% lower median integration time, no fewer successful
completions, and both tool-group participants finding at least 5 of 6 seeded mismatches before
their first live API call. With 4 participants the results will be preliminary.

## 6. What we take from this so far

- The drafter can find the kind of assumption that caused the Interview 2 failure, on small
  planted cases. That is the strongest evidence we have, and it is weak: 10 cases we tuned on, one
  run, one scorer.
- The pieces pass their own tests but did not fit together on 2026-11-29. We are integrating late:
  the walking skeleton plan was a thin path that runs on 11/23, but before merge day `main` still
  could not run a scan.
- We cannot say anything yet about whether the tool helps a real handoff.
