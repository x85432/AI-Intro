# Evaluation report

Group 23 · 2026-11-29, updated 2026-12-24 · Owner: 吳弘叡 (x85432). Prompt results from 鐘邦郡 (bonginn),
user testing from 方騏為 (Cactex).

This report started as our CP2 interim report. It was updated on 2026-12-24 with the rerun on `main`,
one real Gemini run and the real-bug cases. It summarises our evidence and lists what we
have **not** tested. Most of our evidence is about the pieces of the tool. We have no evidence
yet that `HANDOFF.md` makes a real handoff faster or safer.

§3.1 and §3.2 keep the 2026-11-29 results, which came from branches that were still open, next to the
2026-12-24 results on `main`.

## 1. What we want to know

| # | Question | How we answer it | Status |
|---|---|---|---|
| Q1 | Can someone outside the team use the tool, and does the checklist help them notice assumptions? | Two user-testing sessions (§4) and one receiver test on 2026-12-24 (§4.1) | Done; all three have strong limits |
| Q2 | Does the drafter find the assumptions we planted, without too much noise? | Prompt test suite: 10 cases with an answer key, one revision cycle; one real run on `stream_demo`; real bugs from public projects | Done once each (§2) |
| Q3 | Does the pipeline run from input to `HANDOFF.md`, and does `mark` record evidence correctly? | Unit tests, contract tests, an end-to-end run on `examples/stream_demo` | Yes with fake data on `main` (§3); one real Gemini `scan` (§2.1) |
| Q4 | Does a reviewed `HANDOFF.md` reduce the effort of a real handoff? | The CP1 study: 4 external participants, 2 with code + README, 2 with code + README + `HANDOFF.md` | **Not done. No data** |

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
- The 10 cases are the set we tuned the prompt on. §2.2 has cases
  that were not used for tuning.
- The prompt suite calls the drafter directly. It does not go through `scan`.

### 2.1 One real run of `scan` on `stream_demo` (2026-12-16)

The real drafter, called through `scan` on `trend.py` and `simulator.py` without the answer key, wrote
4 items. Of the 6 planted assumptions it found **2, found 1 partly and missed 3** (batching, units and
record spacing). The output was in English. This is lower than the 8 of 9 on the prompt suite, which we
also used for tuning. Output and scoring: `docs/eval/stream-demo-2026-12-16/`.

### 2.2 Bugs from public projects

We checked whether the draft raises the assumption behind bugs that really happened elsewhere. None of
these cases was used to tune the prompt. The two groups were made differently, so read them separately:

| Group | Input and method | Result |
|---|---|---|
| Six bugs closed in 2026 (OpenCTI, Donkey Kit, cryptotrader, PG&E billing, OWASP Nest, memU) | Original code before the fix, **full `handoff scan`**, as a user runs it | **0 of 6** |
| The same six bugs | The drafter alone, no filter and no detector | 2 of 6 (Donkey Kit, memU) |
| Three known issues (Requests #4186, NetExec #1533, pandas #51015) | Shortened copies that we wrote; each failure reproduced locally | 3 of 3, NetExec only partly |

**The 0 of 6 is our main result**, because it is what a user gets. The poster and the video show 5 of 9:
the drafter-only 2 of 6 plus the 3 shortened copies. That number does not describe the full tool.

Why the full tool did worse (#35, `docs/eval/real-issues-cli-flash-lite/RESULTS.md`):
- In 2 of the 6 cases the secret filter skipped the file with the bug, because it treats ordinary code
  such as `api_key: str` as a secret.
- The full run also produced fewer items than the drafter alone (19 against 64 over seven cases,
  including one reserve case). We did not test why.

Limits: six hand-picked cases, one run each, one scorer. The OWASP Nest case was first scored a hit in
the drafter-only run and changed to a miss after comparing it with the written rule. For the three known
issues the model ID and raw output were not saved.

This shows whether the *draft* contains the problem. It does not show that a receiver would notice it.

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

**Rerun on `main` (3d6c44b), 2026-12-24, fresh clone: 317 passed, 0 failed.** `test_filters.py` 98,
`test_inputs.py` 60, `test_cli.py` 58, `test_writer.py` 37, `test_drafter.py` 31,
`test_prompt_eval.py` 16, `test_detector.py` 13, `test_contract.py` 4.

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

Both causes were fixed on 2026-12-12, the filter in #29 and the `force` parameter in #24. The rerun on
`main` is at the end of this section.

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

**Rerun on `main` (3d6c44b), 2026-12-24, fresh clone, no workarounds:**

| Step | Result |
|---|---|
| `scan` of `trend.py` and `simulator.py` with `--fake` | Wrote 3 items |
| `mark A-01 mismatch` with `inspect_sample` evidence | Accepted; status line shows 1 mismatch |
| `mark A-02 verified` with the evidence `ok` | Refused, exit code 1 |
| Second `scan` to the same file | Refused, says 1 of 3 items is already marked |
| `scan` of a folder that contains a `.env` | `.env` skipped and listed |
| `scan` without `--fake` and without an API key | Clear error, no file written |

The path works on `main` with fake data. When it first worked is recorded in `docs/merge_day.md`. The
real drafter ran through `scan` once (§2.1); we have not repeated that on 2026-12-24.

### 3.3 Detector on `stream_demo`

The detector finds 3 hints: the fixture `fixtures/readings.json`, the `json.load` in
`simulator.py:8` and the replay loop in `simulator.py:10`. It finds nothing in `trend.py`, where
all six planted assumptions are. The data enters `trend.py` as a function parameter, which the
detector does not look for (a limitation Daniel recorded in the prompt log). This fits our design
(the drafter reads the full files and the hints are optional), but it means the detector adds
little on this example.

## 4. Q1: User testing

Details, one row per participant, are in `docs/design_rationale.md` §6.

We held two sessions with one outside participant each. In the first, P2 followed our process by hand,
as an author. In the second, P1 used the tool as a receiver on a real lab project. Both found the idea
useful, both got stuck on what to do next, and both found the workflow cumbersome. We have not tested an
outside author and an outside receiver on the same handoff, a project whose answers were held back, or
whether the checklist saves time.

| | Session 1 | Session 2 |
|---|---|---|
| Date | Early November 2026 (exact date not recorded) | Recorded as 2026-11-24, not confirmed: in git, `mark` first appears on 11/28 and a working `scan` on 11/29 |
| Participant (outside the team) | P2, a team member's internship colleague (LLM acceleration), as author | P1, a senior student in a team member's lab, as receiver |
| What they tried | Our process done by hand (the tool was not built yet) on his work with a pre-release driver SDK, before asking his mentor | The tool on a real lab project, with a spec written from its existing handoff document (our answer key), then `mark` |
| What was useful | A good step-by-step way to find hidden problems; expects more confidence when asking his mentor | Removes some of the mismatch between the two sides |
| Where they got stuck | Sometimes did not know the next step; putting files in by hand was troublesome | Did not know how to answer the questions; `mark` felt cumbersome |
| What we changed | The step-by-step flow diagram in `docs/CP2_PLAN.md` §1 (drawn 2026-11-23) | Plan a UI for `mark` in Phase 3 (not in CP2) |

Across both sessions: both participants found the idea useful, both got stuck on what to do next,
and both found the workflow cumbersome. Limits: two people, one each; session 1 did not use the
software; session 2's spec contained the answers. These are early observations only.

### 4.1 Receiver test on 2026-12-24

One person from outside the team, working through Claude Sonnet, played the receiver on a small project with
six planted differences. They asked about 4 of 6 before seeing `HANDOFF.md`, and about 1 more after it (missing
values, from a tool item). Cactex scored the session independently and got the same totals. Limits: one person,
no comparison without the list, an owner who knew the answers, and no recorded times. The files alone do not
show that a person took part; that rests on x85432's account.
Record: `user_testing/cp3_session/results/receiver_record.md`.

## 5. What we have not tested

| Gap | Why it matters | Plan |
|---|---|---|
| Repeated real runs through `scan` | One run on 2026-12-16 (§2.1); we do not know how much results vary | Run it several times and report the range |
| A held-out project with people | The real-bug cases (§2.2) were not used for tuning, but no person worked with them | An outside author and receiver on a project whose answers are held back |
| `stream_demo` as a test leaks its answer key | Scanning the folder also reads `expected.json`, which contains the planted assumptions and the real environment. A real run would send the answers to the model | README step 2 scans only `trend.py` and `simulator.py`; the 2026-12-16 run did the same |
| Secrets written as prose in `--spec` files | `--spec` files now go through the same filter and sensitive ones are refused (#40), but a sentence such as "The API key is ..." is not caught | Not done |
| Repeated runs and an independent scorer | One run per prompt, scored by AI and accepted by its author | Not done |
| Output language | The revised prompt answers in English in 9 of 9 cases | Next prompt revision |
| A real receiving engineer | P1 played the receiver in session 2. We did not record whether P1 really received that project, so we cannot claim anyone did a real handoff from the receiving side (same gap as CP1) | Phase 3 |
| Rescanning a changed project | CP1's workflow flags changed items on rescan; we only refuse to overwrite an existing `HANDOFF.md` | Not done |
| Non-Python input and large projects | Only small Python files have been scanned | Not done |
| Q4, the comparative study | This is the main claim of the project and has no data yet | Not done; the design and CP1 targets below still stand |

CP1 targets for the study: at least 30% lower median integration time, no fewer successful
completions, and both tool-group participants finding at least 5 of 6 seeded mismatches before
their first live API call. With 4 participants the results will be preliminary.

## 6. What we take from this

- The drafter can find the kind of assumption that caused the Interview 2 failure, on small
  planted cases (8 of 9). On code it was not tuned on it finds much less: the full tool found
  0 of 6 real bugs, and 2 of 6 planted assumptions in `stream_demo`, plus 1 partly.
- The secret filter is the clearest thing to fix next: it hides files that only pass a key as a parameter.
- So the draft is a starting point, not a complete list. This is why the author must review it and why
  `HANDOFF.md` says it may be incomplete.
- Passing tests did not mean a working tool. The path was planned for 11/23, but scan to mark first ran
  on `main` on 2026-12-14, after the CP2 deadline.
- We have no outcome data: we cannot say whether the tool makes a real handoff faster or safer.
