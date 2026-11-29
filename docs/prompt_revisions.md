# Prompt revision record

## Revision 1 — record shape, nulls and coverage links

Status: baseline and revised model runs completed. Two targeted misses were
addressed in the observed outputs; regressions remain. Semantic scores below are
an **AI-drafted assessment accepted by bonginn on 2026-11-29**.
Confirmation: 「這個評分草稿ok」 in chat; not an independent blind rescore.

### Baseline evidence

- Model: `gemini-3.5-flash-lite`; temperature 0; max output tokens 32000;
  hint mode `none`. All ten cases completed.
- Inputs and expected answers: `tests/prompt_cases/cases.json` and its source files.
- Original prompt: `docs/eval/baseline-flash-lite/run.json`, `system_prompt`.
- Original outputs: case JSON files in the same directory. The answer key was
  never sent to the model.
- AI assessment draft: `docs/eval/baseline-flash-lite/assessment_draft.md`.
  Author-accepted AI assessment: 6 hits, 2 misses, 1 disputed expected finding;
  case 09 is a separate passing negative control. Item-level noise labels appear in the comparison.

Observed failures: case 01 misses the single-record/batch question; case 10 misses
an explicit null item. In cases 01 and 10, three missing_handling coverage cells
have no item links and are dropped. Case 05 contains inaccurate arithmetic impacts;
case 07 invents a possible downstream null requirement not supported by supplied code.

### Prompt change

The repository-root `CLAUDE.md` is now the exact runtime system prompt. It keeps
the baseline instructions and adds a targeted pre-submission review:

1. Trace external records into consumers; distinguish delivery shape from fields,
   and ask about single records, collections and replay without claiming actual batches.
2. Check missing and null values independently at lookups and unsafe operations.
   Returning a nullable value is not itself evidence of a non-null requirement.
3. Audit every found/missing_handling cell for an existing same-category item key;
   review all seven categories and do not invent none_found to conceal missing work.
4. Explain concrete impacts precisely, including zero versus negative denominators.

No case inputs, expected answers, model-generation settings or validator semantics
were changed in this prompt revision. Moving the prompt to CLAUDE.md changes its
storage; the added instructions change the text sent to the model.

### Rerun

```bash
HANDOFF_MODEL=gemini-3.5-flash-lite python3 scripts/run_prompt_eval.py --out docs/eval/revised-flash-lite
```

Use the same `none` hint mode. Review both outputs with the same rubric, including
regressions, noise and coverage warnings. Case 05's ambiguity must be resolved
consistently rather than silently removed from one side of the comparison.

| Measure | Baseline | Revised |
|---|---|---|
| Completed cases | 10/10 | 10/10 |
| Expected findings | 9 | Same 9 |
| Proposed hits/misses/disputed | 6 / 2 / 1 | 8 / 0 / 1 |
| Negative control | Case 09 passes | Case 09 passes |
| Proposed noise items | 1 | 3 |
| Exact duplicate items identified | 0 | 0 |
| Emitted items | 25 | 30 |
| Items needing further review | 2 | 1 |
| Coverage cells dropped for absent item links | 3 | 0 |
| Cases emitting English against instructions | 1 | 9 |

### Observed outcome and remaining gaps

Revised case 01 A-03 asks about single versus batched records. Revised case 10
A-02 explicitly identifies missing/null value. The six other accepted targets
remain present. Case 05 is still disputed and is not counted as a clean hit.
All model item citations stay within valid source lines, and all statuses are uncertain.

The item-level noise count concerns unsupported core findings, separately from
factual accuracy of impact descriptions. Revised case 04 A-05 wrongly calls a list
unordered; case 06 A-02 and case 07 A-02 invent downstream non-null requirements.
The baseline has that unsupported null requirement in case 07 A-02. Mathematical,
exception-type and HTTP-status inaccuracies remain in other relevant findings.
Language compliance regresses: all nine revised cases with items emit English.

Full case evidence, scoring rules, limits and all proposed item labels are in
`docs/eval/comparison_draft.md` and `comparison_draft.json`. Bonginn accepted the
assessment on 2026-11-29; report it as AI-drafted and author-reviewed. The original
worksheets are untouched historical templates. Case 05 remains disputed.

This is prompt tuning on a development set. A single before/after run is preliminary
evidence, not proof of generalization or a controlled estimate of stochastic variation.

### Availability change, separate from the prompt revision

The earlier `gemini-3.6-flash` run in `docs/eval/baseline` completed three cases and
failed seven due to 503/504 service errors. Those errors are not semantic misses.
The replacement baseline reran all ten cases on Flash-Lite with the original prompt.
The model switch is an availability workaround and is not counted as a fixed prompt failure.

## Post-evaluation integration clarification — single-line fields and IDs

At the writer owner's request, CLAUDE.md now explicitly requires one sentence per
natural-language field and no newline characters in any string field. It also
explains that the model supplies internal keys, while the application assigns
A-01 onward to AI items; H-prefixed IDs are reserved for human additions.
The existing to_result numbering implementation is unchanged.

This clarification was added after both recorded Flash-Lite runs. The saved prompt
snapshots and scores remain unchanged and do not measure this latest wording.
No new model evaluation or guarantee of formatting compliance is claimed.
