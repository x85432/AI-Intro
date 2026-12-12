# AI assistance log — prompt evaluation PR

Tool: Codex (GPT-6 family; exact serving revision not recorded). This log concerns
the second PR on `feature/prompt-eval`, not the original drafter implementation.

## Instructions and adopted output

| User instruction / context | Adopted output |
|---|---|
| 「1. 建立至少 10 個 case、預期結果與評估 runner。這要怎麼做？」 followed by 「好 開始」 | Ten synthetic cases, expected-answer manifest, evaluation runner, usage documentation and runner tests. |
| User reported 「卡住了」 after three completed cases. | Explicit API timeout, disabled SDK retries, progress messages, saved-error handling and resume support with tests. |
| User supplied 503/504 results for seven failed cases. | Explicit retry-errors option with prior attempts preserved; regression tests. |
| 「直接換模型好了」 | Default changed to gemini-3.5-flash-lite; separate full baseline retained alongside the failed original run. |
| User supplied all ten completed Flash-Lite baseline cases. | AI inspected outputs and proposed a baseline assessment. Initial 7/9 estimate was corrected to 6 hits, 2 misses, 1 disputed finding after inspecting arithmetic claims in case 05. |
| 「好 開始」 after the agreed baseline-review and prompt-revision steps. | Runtime system prompt moved to CLAUDE.md and revised for record shape, nulls, coverage links and precise impacts; prompt card and revision record created. |
| User supplied all ten revised completions. | AI compared saved inputs and both outputs; produced per-item labels, comparison JSON/Markdown and documented improvements and regressions. |
| 「這個評分草稿ok」 followed by 「好 go ahead」 for submission preparation. | Recorded bonginn's acceptance and prepared the second PR's files for human staging and submission. |
| Writer-owner requirements quoted by the user: 「每個欄位一句話，不要換行」 and AI IDs start at A-01 with H- reserved for manual additions; followed by 「好 幫我改一下」. | Added explicit single-line/single-sentence and numbering instructions to CLAUDE.md; recorded that this wording postdates the saved evaluations. Runtime ID assignment and original evaluation records were not changed. |

The numbered-source prompt, seven categories, two-person human verification
workflow, output schema, and human ownership rules came from the repository plan
and the discussion. No answer-key content is sent to the model. Gemini, rather
than Codex, produced the real evaluation answers; their exact prompt snapshots,
model settings and outputs are retained under docs/eval/.

## Human involvement and remaining limits

- Bonginn ran the real evaluations in their own terminal and accepted the scoring
  draft in chat on 2026-11-29. This was not an independent blind rescore.
- The implementation, test code and explanatory documents in this change were
  AI-written. Human review/acceptance does not mean a human wrote or edited a test.
- Scores retain the disputed ordering case, increased noise, incorrect impacts
  and the language-compliance regression. No unperformed user study is claimed.
- The originally proposed coverage helper, timeout/resume behavior and prompt
  revision were adjusted during the conversation as documented above. This log
  records adoption and corrections, not a claim that every AI output was accepted.
- API keys were not included in the fixtures or conversation. The earlier SDK
  installation affected the shared Python environment because an old temporary
  venv path lacked its configuration; that environment change has not been restored.

The author staged, committed and pushed the initial evaluation change (6b5f553).
For the later single-line/numbering clarification, the user explicitly requested
"commit and push", delegating staging, commit and push of those three changed files
to Codex. The PR description was AI-drafted at the user's explicit request and
submitted by the author. AI has not submitted GitHub reviews or written new
DECISIONS.md reasoning for this change. These distinctions must not be presented
as human-written code, tests or descriptions.
