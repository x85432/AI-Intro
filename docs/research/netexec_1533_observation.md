# NetExec #1533: preliminary observation

Observation date: 2026-12-17 (Asia/Taipei).
Input: `examples/real_world_cases/database_names/input/lookup.py`.
Source: https://github.com/Pennyw0rth/NetExec/issues/1533

## Supplied model output

This records the user's screenshots, not an independent Gemini rerun. The user
was instructed to start the backend with `HANDOFF_MODEL=gemini-3.1-flash-lite`
before the successful run. That is the intended model, not independently captured
server metadata. Earlier attempts failed with 503; a separate 2.5 Flash probe
returned 404. Exact attempts, prompt hash, coverage and raw response are missing.

- A-01 (`format`, lookup.py:10): expects iterable dictionary rows and an empty
  string key for the username. Additional interface concern, not the target bug.
- A-02 (`format`, lookup.py:17): expects a backslash in the username. Additional
  format risk, not a second detection of the historical null-handling failure.
- A-03 (`null`, lookup.py:11): assumes missing usernames are the literal string
  `NULL`. The question explicitly asks whether the value is that string or Python
  `None`. The impact says a real None or empty string bypasses the check and
  leads to invalid-data processing. It does not name the later AttributeError.

Assessment: the target null-representation assumption was identified; the crash
consequence was described incompletely. Count one target finding. Human final
scoring and archiving of the original generated Markdown remain pending.

## Local verification

Run `python3 examples/real_world_cases/database_names/verify_names.py`.
The script imports only the adapted input and uses a local connection double.
No SQL statement is executed against a database and no network request is sent.

Expected checks: a domain-qualified name returns an entry, literal `NULL` is
skipped, Python `None` raises AttributeError, and a name with no backslash raises
IndexError. The captured local outcomes are in `netexec_1533_local_check.json`.
These fixtures demonstrate the reduced consumer's behavior, not a full NetExec
environment or evidence that an actual team handoff failed.

The report concerned an old build (`f6b0896`); maintainers stated main already
handled None. Public issue familiarity/training contamination cannot be excluded.

## AI assistance

Codex authored the reduction and local verification script, interpreted supplied
screenshots, and wrote this record. No new live model run is claimed.
