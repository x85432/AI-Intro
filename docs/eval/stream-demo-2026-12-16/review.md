# Real Gemini run of `stream_demo` through `scan` (2026-12-16)

`HANDOFF.md` in this folder is the unedited output of:

```bash
python -m handoff scan examples/stream_demo/trend.py examples/stream_demo/simulator.py -o HANDOFF.md --force
```

Run by DanielTeng0811 on 2026-12-16 at about 22:29 (Taiwan time), one run, default model setting
(`gemini-3.5-flash-lite`; the output file does not record the model). `expected.json` was not
scanned, so the model did not see the answers.

| Planted assumption | Category | Found? | Item |
|---|---|---|---|
| G-1 one record at a time | timing_batching | No | — |
| G-2 `value` is never null | null | Partly: right problem, cites line 15 instead of 16 | A-03 |
| G-3 local time format | format | Yes | A-02 |
| G-4 timestamps always increase | ordering | Yes | A-04 |
| G-5 values are in °C | units_sign | No | — |
| G-6 records are 60 s apart | volume | No | — |

**Result: 2 found, 1 partly, 3 missed.** A-01 (JSON keys in `simulator.py`) is a reasonable extra item.

Other problems in this output:
- It is in English, although the prompt asks for Traditional Chinese when there is no spec.
- The coverage table has no row for `trend.py`: the detector does not see data that arrives as a
  function parameter, so A-02 to A-04 are listed under `simulator.py`.
- G-1, the failure from our interview, was missed here, although the revised prompt finds the
  similar prompt-suite case 01.

Limits: one run, scored by Claude against `expected.json`; no second person has scored it.
