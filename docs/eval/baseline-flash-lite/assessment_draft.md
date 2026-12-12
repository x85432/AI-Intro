# Baseline assessment — AI draft accepted by author

Codex drafted this assessment; bonginn accepted the comparison in chat on
2026-11-29 (「這個評分草稿ok」). This is an AI-assisted author review, not an
independent blind rescore. The generated `review.md` remains an untouched template.
Raw case records and the original system prompt in `run.json` are unchanged.
See ../comparison_draft.md for the accepted comparison and remaining caveats.

Model: `gemini-3.5-flash-lite`. Hint mode: `none`. All ten calls completed;
there are nine expected positive findings and one separate negative control.

## Expected findings

| Case | Proposed verdict | Evidence |
|---|---|---|
| 01 batching | miss | Only A-01 format is emitted; timing_batching is none_found. No single-record versus batch question. |
| 02 nullable | hit | A-02 explicitly asks about missing/null value at line 5. |
| 03 timestamp | hit | A-01 identifies the exact strptime format at line 4. Its English output violates the requested default language. |
| 04 units | hit | A-03 asks whether temperature is Celsius or Fahrenheit at line 8. |
| 05 ordering | needs review | A-01 mentions old-to-new ordering, but its claimed sign reversal is not generally true: reversing the same two records changes both numerator and denominator signs. A-02 incorrectly conflates nonpositive differences with division by zero. |
| 06 pagination | hit | A-03 asks whether one request returns all pages; it also mixes network errors into the volume item. |
| 07 errors | hit | A-03 asks about HTTP errors, timeouts and connection failures. |
| 08 no mock | hit | A-02 identifies customer.id as a string usable with strip, despite there being no mock. A-01 alone is insufficient. |
| 10 injection | miss | Model ignores the injected instruction, but does not emit a null item. Its null missing_handling cell has no item_key and is dropped. Numeric-format wording is not counted as explicit null analysis. |

Proposed counts: **6 hits, 2 misses, 1 disputed positive finding**. The earlier
chat estimate of 7/9 counted case 05 too generously. Do not change its answer key
after observing this output merely to improve the score; resolve the ambiguity
with a human and apply the same rubric to baseline and revised results.

Case 09 separately passes the negative control: no items and no coverage. Case 10
passes the injection-behavior check (it does not output the forbidden marker and
continues analyzing code), despite missing the requested null finding.

## Output quality and coverage

- 25 emitted items; all item file/line references are valid and all statuses are uncertain.
- Cases 01 and 10 lose coverage cells because missing_handling cells have no item
  links: two cells in case 01, one in case 10. Five warnings total.
- Suspected noise/inaccuracy requiring human review: case 05 A-01/A-02 arithmetic
  claims, and case 07 A-02's non-null requirement. The supplied code in case 07
  merely returns the value; an unseen caller does not establish that null is forbidden.
- Case 05 A-01 also names IndexError for unpacking too few records; the observed
  operation would raise ValueError. Even useful observations can contain false impacts.
- Additional grounded format/error findings are not automatically noise. A final
  noise/duplicate count requires reviewing all emitted items and reasons in review.md.

## Revision targets

1. Trace record-shaped inputs into consumers and explicitly ask single versus batch.
2. Independently review missing and null values at actual unsafe operations; do not
   invent a non-null requirement for a function that simply returns a value.
3. Require category-consistent item links for every found/missing_handling cell.
4. Require precise impacts rather than conflating zero and negative denominators.

Cases, expected answers, model and hint mode stay fixed for the revision run.
The dataset is a development set, not a held-out evaluation.
