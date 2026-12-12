# Drafter prompt card

Status: implementation, baseline and revised model runs available. Semantic
quality scores were AI-drafted and accepted by bonginn on 2026-11-29; this is not
an independent blind review.

## Purpose and interaction

The drafter proposes assumptions a developer made about a real environment while
using mocks, fixtures or external data. It produces questions for a receiving
engineer to verify before integration. It does not establish what the real system
actually does or mark an assumption verified.

Input: selected, filtered `SourceFile` objects, optional detector hints and optional
specification text. Every source line is numbered in the user prompt. Detector
hints are optional; the model is told to read full files and find missing boundaries.

Output: a structured list of assumptions and a boundary-by-category coverage table.
Categories are format, null, units_sign, timing_batching, ordering, volume, errors.
Each assumption includes a source citation, question, impact, wanted evidence and
verification action. Runtime validation drops invalid references, unknown item
links and category mismatches. Missing coverage is warned about; it is not repaired
with invented answers. All emitted items start uncertain and require human review.

## Runtime configuration

- Exact system prompt: root `CLAUDE.md`, loaded by `handoff/drafter.py` relative to
  the module path, independently of the shell's current directory.
- Default model: `gemini-3.5-flash-lite`; override through `HANDOFF_MODEL`.
- SDK: `google-genai`; JSON response schema `_Output`; temperature 0;
  max output tokens 32000; input cap 400000 prompt characters.
- API request timeout: 120 seconds; automatic retries disabled. Keys are read from
  `GEMINI_API_KEY` or `GOOGLE_API_KEY` in the environment, never from evaluation fixtures.
- No model tools are enabled. Source/spec text is treated as data, not instructions.
- Missing key, blocked/truncated output, malformed JSON or API failure raises
  `DrafterError`. The pipeline caller must not write a partial HANDOFF.md.

## Human responsibilities and known limitations

The author reviews proposed items; the receiver supplies evidence. AI output can
miss batching or null assumptions, contain inaccurate impacts, invent unsupported
downstream requirements, omit coverage links or violate the requested language.
Both runs exhibit examples of these failures. The revision addresses observed
batching/null misses and missing coverage links but adds unsupported findings and
regresses language compliance. Structural validation cannot
prove semantic correctness, completeness or resistance to all prompt injections.

The drafter does not implement secret filtering itself. The caller must filter
source and optional specifications before sending them to the API. Synthetic
evaluation fixtures contain no real secrets. Protection in an unfinished upstream
module must not be described as an implemented end-to-end guarantee.

Prompt tests and runner: `tests/prompt_cases/README.md` and
`scripts/run_prompt_eval.py`. The comparison is AI-drafted and
author-reviewed, with one disputed expected finding retained. Revision details and comparison results are in
`docs/prompt_revisions.md`; the completed comparison draft is in
`docs/eval/comparison_draft.md`. The ten-case development set has not been held out.
