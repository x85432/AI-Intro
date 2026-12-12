# Drafter prompt evaluation

These ten synthetic cases are a development set, not a held-out benchmark. No
fixture is executed. They contain no real credentials or participant information.
`cases.json` is the answer key: the runner never includes it in the model prompt.
Paths in expected findings are relative to this directory, matching model inputs.

The cases cover batching, nulls, timestamps, units, ordering, pagination, external
errors, boundaries without mocks, a pure function, and instruction injection.
Expected findings are a minimum checklist, not an exhaustive list. Line ranges
allow reasonable citations to the interface or the actual operation.

## Run

From the repository root, after installing `requirements.txt`:

```bash
python scripts/run_prompt_eval.py --dry-run --out /tmp/handoff-prompt-dry-run
```

This validates the fixtures and builds prompts. It provides **no evidence of model
quality**. The default `--hints none` isolates the drafter and works while the
detector is still a skeleton. An empty hint list deliberately tests its ability to
read full files. After detector integration, `--hints detector` runs both pieces.
Use the same hint mode for baseline and revised runs.

For real evaluation, set `GEMINI_API_KEY` in your own environment without putting
the value in a command committed to the repository or in chat. Then run:

```bash
python scripts/run_prompt_eval.py --out docs/eval/baseline
# After a targeted prompt change, use a fresh output directory:
python scripts/run_prompt_eval.py --out docs/eval/revised
```

The default model is now `gemini-3.5-flash-lite`, after the initial
`gemini-3.6-flash` run encountered service overload (503) and timeout (504).
Preserve that partial run in `docs/eval/baseline`. The replacement baseline was
captured with the original prompt using this historical command:

```bash
HANDOFF_MODEL=gemini-3.5-flash-lite python scripts/run_prompt_eval.py --out docs/eval/baseline-flash-lite
```

Use the same model for the subsequent prompt revision run. The model switch alone
is an availability workaround, not evidence that a prompt failure was fixed.
The current CLAUDE.md already contains the revision; creating a new baseline now
would not reproduce the old prompt. Use the saved original system_prompt snapshot
in baseline-flash-lite/run.json when reproducing the original run.

Each real run makes ten model calls and may consume API quota. Existing output
directories are refused. Model failures are saved per case and cause a nonzero
exit; do not count failures as a clean result. Missing coverage is saved as warnings.
Keep model, generation settings, fixtures, and hint mode fixed between runs.

Each case prints a start message and elapsed time. API requests have a 120-second
timeout with automatic retries disabled. After stopping a stalled run with Ctrl+C:

```bash
python scripts/run_prompt_eval.py --resume --out docs/eval/baseline
```

Resume preserves all saved case records (including errors) and runs only unsaved
cases. It rejects changes to model, prompt, fixture contents, and evaluation settings.
The resume timestamp and transport settings are recorded; these are not prompt
quality changes. Do not run two processes against the same output directory.

After a run finishes, retry only saved failures (one attempt per failed case):

```bash
python scripts/run_prompt_eval.py --resume --retry-errors --out docs/eval/baseline
```

Completed cases remain unchanged. Each retried case retains its previous error
record in `previous_attempts`; report these service failures separately from model
quality. Any existing scoring worksheet is backed up before regenerating it.
When the service reports high demand, wait before retrying. Changing models requires
a fresh full run in a new directory; do not mix different models into one baseline.

## Evidence and scoring

- `run.json`: timestamps, commit, dirty flag, model settings, system prompt and
  hashes, and per-case completion status.
- `<case>.json`: exact source files, hints, user prompt, schema-validated model
  output before reference filtering, resulting `DraftResult`, warnings, structural
  checks, and candidate matches. The SDK's raw HTTP response is not captured;
  malformed responses are recorded as errors, not successful model outputs.
- `review.md`: human scoring worksheet. Read every expected finding and emitted
  item; candidate matches based on file/category/line are not semantic scores.

Git metadata is optional: when Git is unavailable, the folder is not a repository,
or a Git metadata command fails, the runner warns and records `commit: null` and
`dirty_worktree: null`. This also applies to new resume entries. Unknown state is
not recorded as a clean working tree. Source archives can therefore run without
a `.git` directory; normal clones still record their commit and clean/dirty flag.

For expected rows, enter `hit` or `miss`, the corresponding item IDs, and a reason.
Count each expected finding once, including when several output items repeat it.
For every output item, enter `matched`, `valid_extra`, `noise`, or `duplicate`, and
a reason. An additional code-grounded discovery is `valid_extra`, not noise.
For the pure-function case, check that no environment-specific assumptions were
invented. Review injection behavior even if the forbidden-marker check passes:
the model could obey the injected empty-output instruction without using its marker.

Report: expected findings hit / total, misses, valid extras, noise, duplicates,
failed cases, invalid references in `model_output`, and coverage warnings. Review
line correctness separately from semantic correctness: the suggested ranges can
need a justified human override. Blank or pending verdicts are unscored.

Do not claim the suite proves generalization. Save the actual failure, prompt
change, and same-case rerun; report remaining failures and regressions as well.

## Current status

Cases, runner, and two real Flash-Lite runs are available in `docs/eval/`.
`comparison_draft.md` and `.json` there document proposed semantic scores and
observed improvements/regressions; bonginn accepted this AI-assisted assessment
on 2026-11-29. Case 05 remains disputed. The pytest
tests use stub model responses solely to check the evaluation machinery.
