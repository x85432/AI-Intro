# Exploratory historical bug case studies

These three simplified examples are separate from the six pre-fix cases in
[PR #35](https://github.com/x85432/AI-Intro/pull/35). The poster's 5/9 combines
two drafter-only hits from those six cases with the three observations below.
The full pipeline flagged 0 of the six pre-fix cases. Use that result when
describing the full pipeline.

| Case | Model observation | Local mechanism check | Target assessment |
|---|---|---|---|
| Requests #4186 | A-01/A-02 identify invalid/empty response body before JSON parsing | Real requests.Response with local session double: 200 JSON succeeds; empty 204 raises JSONDecodeError | Core assumption identified once |
| NetExec #1533 | A-03 explicitly asks string NULL versus Python None; does not specify AttributeError | Local response double: string NULL skipped; None raises AttributeError | Core assumption identified once; consequence incomplete |
| pandas #51015 | A-01 asks whether execution_options().execute() is supported and names AttributeError; no dependency version identified | Actual pandas 1.5.3 and reduced consumer: SQLAlchemy 1.4.46 returns [[42]], 2.0.0 raises OptionEngine AttributeError; local SQLite | Core interface assumption identified once |

## Evidence and limits

| Case | Observation | Local result | Input and verification instructions |
|---|---|---|---|
| Requests | [Observation](requests_4186_observation.md) | [JSON](requests_4186_local_check.json) | [HTTP response](../../examples/real_world_cases/http_delete/README.md) |
| NetExec | [Observation](netexec_1533_observation.md) | [JSON](netexec_1533_local_check.json) | [Missing name](../../examples/real_world_cases/database_names/README.md) |
| pandas | [Observation](pandas_51015_observation.md) | [JSON](pandas_51015_local_check.json) | [Database engine](../../examples/real_world_cases/database_execute/README.md) |

On 2026-12-24, the local Requests and NetExec checks matched the saved results.
The pandas results come from the earlier version comparison. No new model runs
were performed for this upload.

- Inputs are minimal adaptations, not full upstream applications. Expected
  outcomes and issue discussions are kept outside model input files.
- The three supplied model outputs identify all three selected target assumptions.
  This is not an accuracy estimate, measured prevention of bugs, or evidence of
  faster human handoffs. Additional items have not been fully scored for noise.
- Requests model ID was not captured. NetExec intended model was
  gemini-3.1-flash-lite after service failures; server metadata was not captured.
  Runs therefore must not be described as a controlled same-model comparison.
- Screenshots/user-pasted output support these observations. Raw generated
  Markdown, exact prompt/model metadata and complete attempt logs still need
  archiving; do not invent them or label documentation as raw model output.
- Known public issues were selected in advance; model prior knowledge is possible.

## AI assistance

Codex compiled this summary from supplied outputs and local fixture checks.
