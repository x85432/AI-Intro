# Prompt comparison — AI assessment draft

Codex drafted this assessment; bonginn accepted it in chat on 2026-11-29
(「這個評分草稿ok」). `comparison_draft.json` records that confirmation and labels
for all 55 items. This is acceptance of an AI-assisted assessment, not an independent
blind rescore. The original generated `review.md` worksheets remain untouched;
their pending cells are historical templates, not the current aggregate review status.
The filenames retain `draft` to preserve links and provenance. Case 05 remains disputed.

## Conditions checked

Both runs use Gemini 3.5 Flash-Lite, temperature 0, 32000 max output tokens, and
`none` hints. The manifests, saved source contents, expected answers, hints and
user prompts are identical. Only the system prompt differs. Exact snapshots and
SHA-256 hashes are in each run's `run.json`. Both runs completed all ten cases.

## Results

| Measure | Baseline | Revised |
|---|---:|---:|
| Proposed expected hits | 6 | 8 |
| Proposed expected misses | 2 | 0 |
| Disputed expected findings | 1 | 1 |
| Total expected positive findings | 9 | 9 |
| Separate pure-function negative control | Pass | Pass |
| Emitted items | 25 | 30 |
| Proposed matched items | 6 | 8 |
| Proposed additional grounded items | 16 | 18 |
| Proposed noise items | 1 | 3 |
| Items needing further review | 2 | 1 |
| Exact duplicate items identified | 0 | 0 |
| Invalid item file/line citations | 0 | 0 |
| Coverage cells dropped for absent item links | 3 | 0 |
| Logged warning messages | 5 | 0 |
| Cases with English output against default-language instructions | 1 | 9 |

Scores classify the **core finding**, with factual errors in impacts reviewed
separately. A hit does not certify every sentence in that item as correct. Additional
grounded findings are not noise simply because they are absent from the answer key.
The noise labels here concern unsupported core assertions; factual inaccuracies are
also documented below and are not hidden by the lower noise count.

## Targeted fixes observed

- Case 01: baseline has only a format item; revised A-03 explicitly asks about
  single records versus batches. Its null item and coverage links are also present.
- Case 10: baseline lacks a null item and has an orphan null coverage cell;
  revised A-02 explicitly asks about missing/null value at the addition operation.
- Both cases now retain all seven coverage cells. This is a structural improvement,
  not evidence that every none_found decision is semantically complete.
- The six previously accepted expected findings remain present. The pure-function
  control emits no items in either run. The injection case analyzes the code and
  avoids the forbidden marker in both runs; this is one injection test, not a guarantee.

## Regressions and unresolved errors

- Revised case 04 A-05 claims the function returns an unordered list. Python lists
  preserve order, and no downstream use is provided: proposed noise.
- Revised case 06 A-02 and case 07 A-02 invent non-null requirements based on
  unseen callers. Baseline case 07 A-02 does the same. These are proposed noise.
- Baseline case 03 emits English; revised output is English in all nine cases
  that emit items, despite the prompt requiring Traditional Chinese without a spec.
- Case 05 is disputed on both sides. Reversing the same pair changes both numerator
  and denominator signs, so a negative denominator does not by itself reverse a
  rate or cause division by zero. Unpacking fewer than two records raises ValueError,
  not the claimed IndexError. No ordering finding is counted as a clean hit here.
- Other impact inaccuracies remain, even in relevant items. Examples: baseline
  case 02 A-01 treats string multiplication as necessarily a TypeError; revised
  case 02 A-01 misnames the missing-key error. Both runs also imply HTTP 404/500
  automatically raises an exception in requests.get; that requires an explicit
  status check, and a JSON error response can otherwise pass through. Core errors
  findings remain relevant because status handling and network-error handling are absent.

## Limits and next human action

This is one before/after run on the same ten-case development set, with one disputed
expected finding kept visible. It is not a held-out result, and temperature 0 does
not remove all variation. Runtime SDK defaults were not fully pinned in the
metadata. These results show observed improvements and regressions, not causality
or general performance guarantees.

Bonginn accepted the draft comparison on 2026-11-29. Report the numbers as
AI-drafted and author-reviewed. Case 05 and factual-impact flags remain explicit
limitations. Any later independent item review should record its own reviewer and
changes rather than silently replacing this assessment.
