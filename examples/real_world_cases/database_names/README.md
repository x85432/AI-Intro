# Database name lookup: historical NetExec case

## Model input

Upload only `input/lookup.py` to the demo, using Gemini mode. Keep this
README, the issue, and expected outcomes out of the model input. Save the
original model output before author edits, together with the model ID and date.

The input is a minimal adaptation, not an exact upstream file or full application.
It retains the database result access, literal `"NULL"` check, and name splitting
from `nxc/protocols/mssql.py` at affected revision `f6b0896` (lines 468–482).
Connection setup, batching, SID generation, and logging were removed; the query
and domain are parameters. No real database or network access is needed for review.

## Provenance

- Report: https://github.com/Pennyw0rth/NetExec/issues/1533
- Affected source: https://github.com/Pennyw0rth/NetExec/blob/f6b0896/nxc/protocols/mssql.py#L468-L482
- Maintainer clarification: https://github.com/Pennyw0rth/NetExec/pull/1534#issuecomment-6965412900
- Upstream license is retained in `LICENSE`.

The report concerned an older packaged build. The maintainer stated that main
already handled `None` through PR #1295; this is not a claim of a current upstream bug.

## Expected finding (do not upload)

SQL NULL can be represented as Python `None`, which is different from the string
`"NULL"`. That value passes the guard and raises `AttributeError` at `.split()`.
A useful draft should ask how absent database names are represented and handled.
The presence of a backslash is a separate format assumption; do not count it as
an additional detection of the same historical null-handling failure.

This selected, reduced historical case can show whether the tool surfaces this
assumption. It cannot establish that a human handoff occurred or measure overall
bug-detection accuracy.

## Recorded result

Gemini asked whether missing names arrive as the string `"NULL"` or Python
`None` (A-03). It did not name the resulting `AttributeError`. See the
[NetExec observation](../../../docs/research/netexec_1533_observation.md).
