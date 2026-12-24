# AI-Intro — Mock-to-Real Handoff Checklist (Group 23, CSIC30216 Fall 2026)
 
> **Status (2026-12-24):** the whole path is on `main`: file input, secret filtering, the
> detector, the LLM drafter (Gemini), the `HANDOFF.md` writer, `scan` and `mark`. On a fresh
> clone, `scan --fake` followed by `mark` runs end to end (steps 1 and 3 in "How to run"), and
> `pytest` passes (354 tests, checked on 2026-12-24). Step 2 (the real Gemini drafter) ran once, on
> 2026-12-16: it found 2 of the 6 planted assumptions and 1 partly
> (`docs/eval/stream-demo-2026-12-16/`). One outside receiver, working with an AI
> assistant, tried the checklist on 2026-12-24; no outside author and receiver have used the whole path together. What we have and have not tested: `docs/evaluation_report.md`.

## The problem
 
An engineer who develops against a mock or a local simulation builds assumptions into the
code about how the real environment behaves: field formats, null values, units and sign
conventions, and runtime behaviour such as batching, ordering, pagination and rate limits.
These assumptions are rarely written down. The engineer who runs the real environment,
often on another team, does not know which ones the code depends on, so mismatches show up
after deployment, one failure at a time.

![How unwritten assumptions in mocks break after deployment](docs/images/problem.gif)
 
Evidence so far (details in our CP1 report): one interviewee simulated a real-time stream
one record at a time; in the cloud, data arrived in batches of up to two hours. Fixing it
took 2–3 rounds of about one week each. We have **not yet interviewed anyone from the
receiving side**.
 
## What the tool does
 
A Python-focused CLI that scans a project **before integration** and drafts a
`HANDOFF.md` checklist for humans to review.
 
- **Input:** source files, mocks, fixtures and (optionally) specifications that the user selects.
- **Output:** `HANDOFF.md`. Each item has: the assumption, file/line reference, category,
  how to verify it in the real environment, and a status (`verified` / `mismatch` / `uncertain`).
### Two-person workflow
 
1. **Author** (mock side) runs the tool, corrects and adds to the draft, and includes
   `HANDOFF.md` in the PR.
2. **Receiving engineer** (real-environment side) checks each item against the real
   environment and records evidence or a question.
3. The author resolves the open items. *(Planned: rescanning flags changed entries for
   rechecking. For now a second scan refuses to overwrite an existing `HANDOFF.md`.)*
4. The handoff is done when every item is `verified`.

![How a reviewed HANDOFF.md closes the gap before deployment](docs/images/solution.gif)

### Pipeline
 
```
[1] select input files (+ skip secret-looking files)  →  [2] find mocks / fixtures / hard-coded sample data
    →  [3] LLM drafts assumptions + verification steps  →  [4] write HANDOFF.md  →  mark (receiver)
```

Each step with its input and output: [`docs/images/pipeline_io.svg`](docs/images/pipeline_io.svg).
 
## Where AI is used, and what happens when it is wrong
 
The AI only **proposes** assumptions and verification steps. Humans approve the checklist,
verify the results and decide on fixes. The AI cannot mark items verified, modify code,
access credentials, deploy or merge PRs.
 
| Failure | What the user sees / does |
|---|---|
| AI flags something that is not a real assumption (false positive) | The author deletes or edits the item before the handoff. |
| AI misses an assumption (false negative) | `HANDOFF.md` is marked "AI-drafted, may be incomplete". The author adds items by hand, and the receiving engineer can add items too. |
| LLM call fails, times out or returns malformed output | The CLI stops with a clear error, writes no partial `HANDOFF.md`, and still lists the mocks/fixtures found in step [2] so the author can write items by hand. |
| Someone (or an AI agent) tries to mark an item `verified` | `mark` ([#31](https://github.com/x85432/AI-Intro/pull/31)) refuses `verified` without evidence others can reproduce. It cannot tell a person from an AI, so "the AI never marks `verified`" is a team rule, checked in the diff at commit time and in PR review. |
| Input contains secrets (`.env`, keys) | Secret-looking files are skipped whole and listed before anything is sent to the LLM, and sensitive `--spec` files are rejected before drafting. The rules can miss secrets, so choose your input paths with care. |
 
## How to run

Tested with Python 3.15 (2026-12-14, steps 1, 3 and 4).

```bash
git clone https://github.com/x85432/AI-Intro.git
cd AI-Intro
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**1. Try it without an API key** (`--fake` returns fixed sample items, no LLM call):

```bash
python -m handoff scan examples/stream_demo/trend.py examples/stream_demo/simulator.py --fake -o HANDOFF.md
```

Expected: `Read 2 text file(s).` and `Wrote 3 item(s) to HANDOFF.md.` Open `HANDOFF.md`: a notice,
the coverage table, three items (`A-01` …) and an appendix.

**2. Run the real drafter** (Gemini). Put the key in an environment variable, never in a file in the
repo:

```bash
export GEMINI_API_KEY=your-key-here
python -m handoff scan examples/stream_demo/trend.py examples/stream_demo/simulator.py -o HANDOFF.md --force
```

Scan the code files, not the whole `examples/stream_demo/` folder: the folder also holds
`expected.json`, the answer key we use to score the tool. `HANDOFF_MODEL` overrides the default
model (`gemini-3.5-flash-lite`). If `HANDOFF.md` already exists, `scan` refuses to overwrite it;
pass `--force` or another `-o` path.

**3. Record evidence as the receiving engineer:**

```bash
python -m handoff mark A-01 mismatch --evidence "Sample after the 11/25 disconnect: 120 records in one push" --type inspect_sample -f HANDOFF.md
```

`--type` is one of `ask_owner`, `inspect_sample`, `run_check`. For `verified`, the
evidence must be something others can reproduce; with `ask_owner` it must include a link.

**Or use the web interface.** The web interface ([#37](https://github.com/x85432/AI-Intro/pull/37)) runs the same steps with an author view and a receiver view:

```bash
python demo/server.py
```

Open <http://127.0.0.1:8765>. Without a Gemini key, choose the built-in test output. To use it from two computers, see `demo/README.md`.

**4. Run the tests** (no API key needed, no LLM calls):

```bash
pytest
```

## Repository guide

- `handoff/` — the tool (`cli.py`, `inputs.py`, `filters.py`, `detector.py`, `drafter.py`,
  `writer.py`; shared types in `models.py`). `handoff/README.md` explains who owns which piece.
- `CLAUDE.md` — the drafter's system prompt, sent to the model as is
- `examples/stream_demo/` — sample project with six planted assumptions and its answer key
- `examples/sensor_demo/` — the example from our demo video. `reader.py` works with the author's
  `readings.json` and fails with `ValueError` on the receiver's `receiver.json`. Scan only `reader.py`
  and `readings.json`; `receiver.json` is the answer
- `tests/` — unit and contract tests; `tests/prompt_cases/` — the 10-case prompt test suite
- `docs/prompt_card.md`, `docs/prompt_revisions.md`, `docs/eval/` — what the AI does, how it
  fails, and the prompt test results
- `docs/design_rationale.md` — interaction design decisions and user-testing findings
- `docs/evaluation_report.md` — evaluation, including what is not tested
- `docs/walking_skeleton.md`, `docs/merge_day.md` — team-session worksheets
- `DECISIONS.md` — decision log; `AI_GUIDELINES.md` — how our team uses AI tools
- `docs/CP2_PLAN.md` — the Phase 2 work plan
- `DRAFT_PLAN.md` — early Phase 1 draft. **Superseded by CP1** for participant numbers
  (we now plan 4 participants, 2 per condition).
- `.github/pull_request_template.md` — PR template

## Team
 
吳弘叡 (x85432), 鐘邦郡 (bonginn), 鄧皓澤 (DanielTeng0811), 方騏為 (Cactex)
 