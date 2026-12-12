# AI assistance — optional Git metadata in prompt evaluation

- Tool/model: Codex (exact serving revision not recorded).
- User instructions: 「給我一個我現在可以做的最小事情」, 「要改什麼？」,
  and 「幫我改一下」, following the CP3 repository audit.
- Observed failure: the main source archive lacked .git; four existing runner
  tests raised CalledProcessError while reading Git metadata. The same main
  revision passed 106 tests in a proper clone.
- Adopted output: Git metadata failures warn and record null for commit and
  dirty_worktree, including on resume. Available metadata stays intact. Added
  regression tests for missing Git, non-repositories, status lookup failure,
  clean/dirty repositories, resume preservation and no API calls in dry runs.
- Files: scripts/run_prompt_eval.py, tests/test_prompt_eval.py and fixture usage
  documentation. AI drafted the implementation, tests and log. bonginn subsequently modified test_dry_run_and_resume_with_unavailable_git_metadata by clearing caplog before --resume and checking the warning afterwards. This ensures the resume warning is checked independently of the initial run.
- Evaluation meaning: this changes metadata availability handling, not the model
  prompt, scoring rubric or historical model outputs. Null means unknown.
- No git staging, commit, push, PR description or DECISIONS.md reasoning is
  performed as part of this edit request.

## Automated validation

- Base: main 4a9eb891924d3195ea7ede647243591ede565a03 plus this uncommitted patch.
- Normal Git working tree: 111 pytest cases passed.
- Source archive without .git: 111 pytest cases passed (previously 102 passed,
  4 failed because Git metadata lookup raised an exception).
- Actual archive dry run and resume: exit 0, ten dry-run records, null commit and
  dirty_worktree in both the initial run and resume entry. No model API call.
- The unavailable-Git tests also reject model calls and check that existing case
  files remain unchanged on resume. These are runner checks, not model-quality results.
- Scoped git diff whitespace check passed. Historical evaluation records are unchanged.
- After bonginn's test modification: 3 targeted parameterized tests passed
  (reported by bonginn); Codex reran the full suite: 111 passed.