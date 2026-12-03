# Design rationale (CP2)

Group 23 · 2026-11-29 · Owner: 方騏為 (Cactex). Draft of §1–§2 by 吳弘叡 (x85432) from
`DECISIONS.md`, the CP1 report and the code; §3 needs the user-testing notes.

> TODO(Cactex): §3 is empty on purpose. We do not write findings we did not observe. Fill in both
> sessions, then add a "Shaped by" line to every decision in §2 that a session changed or confirmed,
> and cite the session in the matching `DECISIONS.md` entry.

## 1. The interaction in one paragraph

Two people use the tool. The **author** wrote the code against a mock or a local simulation. They
run `python -m handoff scan` on the files they choose. The tool writes `HANDOFF.md`, a checklist of
the assumptions the code makes about the real environment, each one phrased as a question for the
other side. The author deletes wrong items, adds missing ones and puts the file in the PR. The
**receiving engineer**, who runs the real environment, answers each item with evidence through
`python -m handoff mark`. An item ends as `verified` or `mismatch`. Only a person can mark it
`verified`.

## 2. Key design decisions and what shaped them

### 2.1 Questions for the other side, not a report and not an automatic fix

The output is a list of questions that only the receiving engineer can answer ("真實環境是這樣嗎？
如果不是，實際是……"), not a report of bugs and not code changes.

- **Shaped by:** Interview 2. The author could not know that up to two hours of data arrive as one
  batch; only the cloud engineer knew. Neither side can close the gap alone, so the tool's job is to
  make the right question reach the right person **before** deployment.
- **Rejected:** letting the AI fix the code (it does not know the real environment either), and a
  free-form "things to watch" list (what Interview 2's ad hoc agent produced, and the code still
  broke on redeploy).

### 2.2 A systematic grid with a visible coverage table

The drafter checks every data boundary against seven categories (format, null, units/sign,
timing/batching, ordering, volume, errors). `HANDOFF.md` shows the whole grid, including cells that
were **not checked**.

- **Shaped by:** Interview 2 said the agent "has no standardized process for an exhaustive search".
  Showing the unchecked cells tells the author where the list may be incomplete, instead of asking
  them to trust it.
- **Rejected:** letting the LLM list assumptions freely; a coverage list with only the checked cells
  (it hides the gaps). `DECISIONS.md` → "2026-11-24 — HANDOFF.md format".

### 2.3 A fixed question format that asks for a concrete answer

Every item reads 我的假設 / 問題 / 請給例子 / 影響, and the question asks for a number, a format or an
example ("一次最多幾筆？").

- **Shaped by:** the batching failure was a quantity (two hours of data). A yes/no question ("does
  data come one at a time?") gets "mostly", which is how the assumption survived the first time.
- The impact line tells the receiver why the question is worth their time.

### 2.4 One Markdown file is the only copy

`HANDOFF.md` is what people read, edit, review in a PR diff and what `writer.parse` reads back.
There is no hidden JSON. The parser is strict and reports every error with its line number.

- **Shaped by:** the checklist travels through PRs and code review, where people already read
  Markdown diffs. Two copies (Markdown + JSON) would drift apart.
- **Rejected:** a hidden JSON block or side file, one big table, a lenient parser that fills in
  defaults. `DECISIONS.md` → "2026-11-24 — HANDOFF.md format".

### 2.5 Evidence must have a source and a concrete result

`mark` requires `--type` (`ask_owner`, `inspect_sample`, `run_check`) and real evidence for
`verified` and `mismatch`, and rejects empty phrases such as "ok", "沒問題", "LGTM".

- **Shaped by:** "looks fine" without a source is the kind of handoff that failed in Interview 2.
- `DECISIONS.md` → "2026-11-24 — What `mark` records, and the evidence rules".
- **User testing (§3, F2 and F5):** both participants found the workflow cumbersome. We keep the
  evidence rules, and plan a UI for `mark` in Phase 3 (not in CP2).

### 2.6 The AI proposes; only a person marks an item verified

The AI may draft items, find evidence and mark `mismatch`. Marking `verified` needs a person to
confirm in an interactive terminal. Every file starts with "AI 草擬，可能不完整".

- **Shaped by:** the CP1 human-AI boundary, and the different cost of the two mistakes: a wrong
  `mismatch` costs a second look; a wrong `verified` hides the problem until deployment.
- `DECISIONS.md` → "2026-11-24 — The AI may find evidence but never mark an item verified".

### 2.7 People can add what the AI missed

Items added by hand get `H-01`, `H-02`, … so they never collide with the AI's `A-` numbers.

- **Shaped by:** the AI will miss assumptions (false negatives). The receiver often knows a pitfall
  the code does not show.
- **Rejected:** ending the file with an open question ("你們的環境還有什麼常讓人踩雷？"): a question
  with no subject is unlikely to be answered; adding an `H-` item is concrete.

### 2.8 Rescanning never overwrites recorded evidence

If `HANDOFF.md` exists, `scan` refuses unless the user passes `--force` or another output path.

- **Shaped by:** our workflow scans twice (early in development and before handoff). By the second
  scan the old file may hold evidence people recorded.
- `DECISIONS.md` → "2026-11-24 — Re-running scan does not overwrite an existing HANDOFF.md".

### 2.9 Secret-looking files are skipped whole and listed

Files that look like secrets (`.env`, keys, `API_KEY=` …) are never sent to the LLM; the CLI lists
what it skipped.

- **Shaped by:** the tool sends source code to an external API, and the author chooses the scope.
- **Status:** promised in CP1, **not implemented yet** (`filters.split_sensitive` is a stub). Until
  it is, `--spec` is refused without `--fake`.

### 2.10 A command-line tool for Python projects

- Chosen in CP1 (§3: "A Python-focused CLI"). The output is a file that lives in the repo and
  is reviewed in the PR, where the handoff already happens.
- TODO(team): write down **why** Python and why a CLI (the Phase 1 discussion is not recorded in
  `DECISIONS.md`). Do not invent a reason; if nobody remembers, say it was the scope we could build
  in one semester.

## 3. What user testing showed

> TODO(team): one row per participant in table 3.1, then one row per finding in table 3.2.
> Participant codes only (P1, P2, …), never names. Write what they did and said, not what we hoped.

### 3.1 Sessions

| Session | Date | Participant | Outside the team? Background | Role they played (author / receiver) | What they used (version, command, example project) | What they did | Where they got stuck or confused (their words if possible) | What they found useful |
|---|---|---|---|---|---|---|---|---|
| 1 | Early November 2026 (exact date not recorded) | P2 | Yes. An internship colleague of a team member; works on LLM acceleration | Author side: lists the questions, then asks his mentor, who knows the real environment | Not the tool (it was not finished). We explained our process and he applied it by hand to his own work, which uses a development (pre-release) version of a driver SDK | Followed our steps to write down possible problems with the development environment before asking his mentor | Sometimes did not know what the next step of our process was. Some steps need files to be put in by hand, which is troublesome (paraphrased) | A good step-by-step way to find hidden problems; thinks the finished tool would give him more confidence when asking his mentor. Wants to try the real tool once it is built |
| 2 | 2026-11-24 | P1 | Yes. A senior student in a team member's research lab | Receiver | One of the lab's own projects. Its existing handoff document is our answer key; we rewrote that document as a spec and scanned the project with it. TODO: version / exact command (real LLM or `--fake`) | Ran the tool on the project, then went through the generated `HANDOFF.md` and answered items with `mark` | Did not know how to answer the questions. `mark` did not feel smooth (paraphrased, not his exact words) | Felt it does remove some of the mismatch between the two sides, but it is still a lot of work; wants the experience to be smoother |

### 3.2 Findings and what we did about them

| # | What we saw (session, participant) | What we changed, or decided not to change, and why | DECISIONS.md entry |
|---|---|---|---|
| F1 | P1 (session 2) did not know how to answer the questions in `HANDOFF.md` | Not addressed yet. TODO(team): decide, or say it waits for the `mark` UI (F2) | — |
| F2 | P1 (session 2) found recording answers with `mark` cumbersome; overall the tool felt useful but troublesome | Planned for Phase 3, not in CP2: a UI for `mark`, so the receiver does not type one command per item. The evidence rules stay | TODO: add the entry |
| F3 | P2 (session 1) found the step-by-step process useful for finding hidden problems, and expects the tool to make him more confident when asking his mentor | No change: supports asking the other side questions instead of fixing code (§2.1) | — |
| F4 | P2 (session 1) sometimes did not know the next step of our process; together with F1, both participants were unsure what to do at some point | The flow diagram in `docs/CP2_PLAN.md` §1 (`docs/images/pipeline_io.svg`, drawn 2026-11-23) shows every step from `scan` to `mark` with its input and output; README \"How to run\" lists the user's steps. Note: P1 still got stuck in session 2, after the diagram existed | — |
| F5 | P2 (session 1) found the manual steps (putting files in by hand) troublesome; together with F2, both found the workflow cumbersome | Same plan as F2: a UI in Phase 3, not in CP2 | TODO: same entry as F2 |

Limits: in session 2 the spec was written from the handoff document we also use as the answer
key, so the tool was given the answers. That session tells us about using the checklist (answering
and marking), not about whether the tool finds assumptions on its own. In session 1, P2 did not use the tool:
he followed our process by hand, so that session tests the idea and the steps, not the software. TODO(team): how many people, whether they were classmates or working engineers, and which
parts of the tool they did not try (for example: real LLM, `mark`, the receiver role).

## 4. What this rationale does not cover yet

- Whether the questions are clear to a real receiving engineer: we have not tested anyone in that
  role.
- Whether the coverage table is understood or ignored.
- Whether two people can finish a full scan → review → mark round on a real project.

See `docs/evaluation_report.md` §5 for the full list.
