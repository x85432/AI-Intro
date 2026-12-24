# AI assistance — interactive handoff demo page

## 2026-12-20 — In-app handoff notifications

- User clarification: selecting a recipient should send the handoff to that
  person; a signed-in recipient should receive an in-app notification and open
  the handoff from their inbox.
- Tool/model: Codex; exact serving model revision not available in this session.
- Adopted implementation: the backend stores recipient-specific notifications
  persistently, serves each inbox only to the selected demo identity, and marks
  an item read when opened. The UI polls the inbox every five seconds while
  open, shows an unread count, and opens the shared handoff from the
  notification. A receiver invite link remains available as a fallback.
- Boundary: this sends an in-app notification inside the running demo; it does
  not send email, SMS, or a chat message. Demo identities are still selected
  display names with shared-code access, not verified accounts. Human review
  remains pending.
- Verification: `node --check demo/app.js`, `python3 -m py_compile
  demo/server.py`, `pytest -q tests/test_demo_backend.py` (19 passed), and
  `pytest -q tests/test_demo_sharing.py` (9 passed, including recipient inbox
  isolation and opening from the notification). A public HTTPS recheck was
  interrupted when the temporary Cloudflare Quick Tunnel returned error 1033;
  the local server health endpoint still responded. Do not claim that the new
  notification flow was verified through the public URL.

## 2026-12-20 — Demo sign-in and named receiver invitations

- User request: add sign-in, let the author choose the handoff recipient, and
  issue the invitation after scanning.
- Tool/model: Codex; exact serving model revision not available in this session.
- Adopted implementation: the author chooses one of the four Group 23 demo
  identities and enters the existing shared creation code when configured.
  The scanned handoff can then be assigned to another listed member. The
  receiver invitation issues a receiver identity token for that assignee;
  another listed identity is rejected by the session API. The author copies
  and sends the generated link manually.
- Scope and limitation: this is a demo identity picker, not individually
  verified accounts, school/GitHub SSO, or automatic message delivery. Anyone
  with the shared creation code can claim a listed author identity, and anyone
  holding a receiver invitation can act as its recipient. Tokens do not expire
  automatically. This behavior must be replaced with verified authentication
  before treating it as a production account system.
- Verification: `pytest -q tests/test_demo_backend.py` (19 passed) and
  `pytest -q tests/test_demo_sharing.py` (8 passed, including the two-context
  frontend integration against local HTTP). Human review and a visual run in
  two browsers remain to be done; no real-user identity or delivery was tested.

## 2026-12-20 — Shared receiver links and persistent handoff records

- User request: 「好 幫我做到這個功能」, referring to an author sharing a link
  so another browser can open the same checklist, validate it and save evidence.
- Tool/model: Codex; exact serving model revision not available in this session.
- Adopted AI implementation: demo/server.py persistence and separate author and
  receiver access tokens, review-before-share, configured network origin and
  creation-code gate, revision checks; demo/app.js share dialog, receiver-link
  startup, polling, evidence draft/conflict protection and restoration; README,
  ignored runtime storage and tests. No shared handoff model contract changed.
- Role labels are capabilities, not verified identities. A person with an author
  token can still use both roles on their own browser; the receiver token cannot
  edit author content. This is a bounded demo, not an account system.
- Authorization: the user explicitly requested implementation after discussion
  of shared links and necessary access restrictions. No deployment, third-party
  account, message to a teammate, staging, commit or push was performed.
- Tests authored by AI: tests/test_demo_sharing.py and its Node VM integration
  script. They exercise two isolated frontend states against real local HTTP,
  restart recovery, authorization limits and stale-write rejection. Human test
  additions and code review remain pending; do not label these human-authored.
- Verification: full Python suite passed (317 tests). Native Dia UI showed the
  author page connected to Python, successfully created fixture output, and
  displayed a disabled share action before review. Full receiver interaction in
  the native browser was not completed; that path was verified by HTTP/VM tests,
  not claimed as a completed visual two-browser test. No Gemini call was made.
- Serving/hosting remains a separate step. The local verification server used
  synthetic fixtures. Default storage is now persistent .handoff-demo-data,
  excluded from Git, rather than a disposable temporary directory.
- Known limits: single process, no account recovery or automatic expiry/revoke
  UI, no distributed deployment support. See demo/README.md for exact setup.


- Tool/model: Codex; exact serving model revision not recorded.
- User request: 「雖然還沒有跑通整個 main 但 你先給我一個完整的 demo 頁面」.
- Context: the user asked for a two-person demo idea after a Claude artifact
  could not be inspected. No layout or content from that artifact was copied.
- Adopted AI output: standalone `demo/index.html` with embedded CSS/JavaScript;
  author review, item editing/removal, H-prefixed human items, receiver evidence
  recording, downloadable Markdown and synthetic source/JSON fixtures, a
  simulated API timeout, and `demo/README.md`.
- Collaboration: an AI helper reviewed the story and disclosure boundaries;
  another checked which local validation tools were available. Both were
  read-only. The primary agent implemented the page.
- Data: all code, payloads and checklist items are invented demo fixtures.
  No model API is called, no actual user study is represented, and the page
  does not prove that the main Python pipeline is integrated.
- Human modifications/review: pending. The implementation and this log were
  generated by AI; do not describe them as human-authored.
- Existing Python code, historical evaluation data, untracked walkthrough and
  user-testing drafts, PR descriptions and DECISIONS.md reasoning are unchanged.
- No staging, commit, push or publication was requested or performed.

## Validation

- Inline JavaScript syntax: `node --check` passed.
- Static HTML and all four generated views: parsed with parse5, zero errors.
- Temporary Node VM / minimal DOM harness: 48 assertions passed, covering scan,
  author review, false-positive removal, required reasons, handoff gating,
  evidence validation, live Markdown export, stable/manual IDs, edit
  invalidation, persistence/restore, reset, timeout and retry. This is logic
  validation, not a real browser click test.
- Read-only code review prompted mobile navigation and darker source/detail
  text for projector readability; those improvements were adopted.
- Browser visual/click verification could not run: the CUA browser host was
  unavailable. No screenshot or visual inspection is claimed.
- A preview server was started on loopback only, port 8765; this is local
  preview, not publication.

## 2026-12-13 — UI cleanup and dedicated branch

- User request: 「幫我把 ui 整理一下 開一個 branch」.
- Branch: `feature/handoff-demo-ui`, created from freshly fetched `origin/main`.
  No staging, commit, push, PR publication or merge was requested.
- Adopted AI changes: split inline styling and JavaScript into adjacent
  `demo/styles.css` and `demo/app.js`; readable CSS, larger operational text,
  stronger contrast, responsive five-chapter progress, and a context-sensitive
  next-action card showing the current role and exact next operation.
- Review actions now use explicit text buttons; source context can collapse
  while the receiver works. The evidence form has three numbered steps, a
  synthetic example and clear save feedback. The next action points to the
  next item without automatically verifying it.
- The guide handles empty lists, role changes, retained uncertain outcomes,
  model timeout/retry and the difference between recording and resolving a
  problem. Initial failures and draft generation remain synthetic.
- AI delegation: one helper edited `styles.css`; another performed read-only
  regression checks. Human source edits remain pending; the user's walkthrough
  is not claimed as an external user study or production end-to-end test.
- Validation after the cleanup: `node --check demo/app.js` passed. The temporary
  Node VM harness loaded the new external script directly and passed 102
  assertions (the original 48 plus 54 guided-flow checks). Static HTML and
  generated workspace/source/output/history views parsed without errors.
- Restoring prior version-1 local state preserves items, evidence and statuses.
  New guidance does not automatically retain, verify or resolve any item.
- Browser visual verification remains unavailable because the CUA browser host
  could not be reached. No browser screenshot or real click test is claimed.

## 2026-12-14 — Connect the complete Python pipeline

- User authorized connecting the workflow to this branch's UI.
- Added a loopback-only stdlib HTTP adapter (`demo/server.py`) and browser API
  integration, fixed-output versus live-Gemini mode, optional selected text files,
  real source inspection, Python integration example, writer-backed edits and
  export, and receiver calls to `writer.mark`.
- Implemented the previously unimplemented writer.mark with validated state/ID,
  required nonempty evidence, targeted section edits, count update, strict parse
  and atomic replacement. This is a local human-operated UI, not authentication.
- Added backend regression tests for complete fixture flow, mark/read-back,
  author-edit invalidation, path traversal refusal and failed-write preservation.
- No credential was requested, read or placed in code. Live Gemini is available
  only when the user sets a key in the server environment. No live API result is
  claimed without such a run. PR descriptions, decisions reasoning and existing
  user-testing drafts were not edited. No commit/push performed.
- Verified using the actual HTTP server and the frontend script in a Node VM:
  health/sample loading → Python batch-failure example → fixture scan → author
  review → receiver mark → official Markdown and parsed statuses. Passed without
  a Gemini call. This exercises real browser-side logic and HTTP, but is not a
  browser rendering/click test.
- Resolved a macOS /var → /private/var temporary-directory alias issue exposed by
  that integration check; added a regression for a symlink workspace container.
- Seven backend integration tests pass, including a mocked Gemini boundary that
  verifies secret-bearing files are removed before the model call.
- Final full Python suite: 299 passed. Frontend offline/guided regressions: 102
  assertions passed. Live Gemini remains unexecuted; it requires user-provided
  server environment credentials and model service availability.

## 2026-12-16 — Render the handoff Markdown

- User request: 「幫我渲染一下 md」, interpreted in the ongoing demo context as
  rendering the output document within the UI.
- Added a formatted default preview with a raw-source toggle. Headings, warning
  blockquotes, bold fields, inline/fenced code, lists and coverage tables render
  locally. Copy/download retain the original writer-generated Markdown.
- Escaped raw HTML and model/user text; no remote renderer, images or executable
  markup. Added checks for escaped pipes, inert script/img strings and valid
  rendered HTML. Human review remains pending; no commit or push performed.

## 2026-12-16 — Actionable Gemini failure messages

- User showed a failed live scan with the previous generic error message.
- Classified DrafterError into missing key, permission, quota, missing model,
  busy service, timeout, rejected request, invalid structured output, truncated
  or empty output, refusal, input size, dependency and network categories.
- Only allowlisted explanations and a numeric API status are exposed; raw SDK
  messages, input text and key values are not returned. Existing detector hints
  remain available and failures do not create a session or partial HANDOFF.md.
- Eight regression cases verify safe categories, no raw marker disclosure,
  preserved detector hints and no partial output. No live API retry performed.
- The user's screenshot alone does not identify which specific failure occurred;
  restart the server to use the new handler, then retry for a classified result.

## 2026-12-16 — Uploaded-source failure context and transient retry

- User showed repeated live-model failures on real Python files; the classified
  error is 503 service unavailability, not proof of an input syntax error.
- Added one delayed retry for 503 only in the UI adapter (two total attempts,
  short jitter). The shared drafter and evaluation runner remain single-attempt.
- Final failure returns filtered source context, selected mode, attempt count,
  hints and the safe API classification, without creating partial output.
- The connected source panel/sidebar now show submitted sources on failure,
  correct mode labels and actual file/filter counts instead of fixed demo data.
  Removed duplicate source panels; the scan spinner distinguishes live Gemini
  from fixed-output mode. The 120-record card remains explicitly synthetic.
- Regression checks cover retry recovery, bounded failure and upload provenance.
  No live request was retried by the assistant; service availability is external.

## 2026-12-16 — Highlight source references

- User asked to highlight the lines related to each item instead of showing an
  entire file without a clear reference.
- Source detail now shows the cited line with a contrasting background and
  gutter, plus five surrounding lines on either side. Full-file mode remains
  available and positions the internal scroll area at the cited line.
- Both uploaded and built-in sources use the same escaped renderer. Invalid
  references are called out rather than highlighting an unrelated line.
- Checks cover line 208, context bounds, full-file mode, first/last line, CRLF,
  invalid references and raw HTML safety. Existing 102 guided-flow assertions
  still pass. Real browser rendering was not verified in this tool session.

### Follow-up: in-project storage path regression

The user supplied a screenshot of `relative_to` failing for an uploaded
verify_response.py under .handoff-demo-data. inputs.collect returns cwd-relative
paths for files inside the current project and absolute paths for external files.
The demo had compared the former against an absolute session source root.
Codex changed the adapter to resolve collected paths before rebasing, without
changing inputs.collect's public contract. Two regression cases now run from an
actual project cwd with internal relative storage and external absolute storage,
including nested upload names, sensitive-file filtering and restart recovery.
Prior temporary-directory tests had not covered the in-project path form.
The test drafter is a stub; no Gemini request or uploaded-source execution is
claimed. These regression tests are AI-authored; human review remains pending.

## 2026-12-20 — Temporary public demo URL

User asked for a usable website URL, then authorized the proposed setup with
「好 幫我做」. Codex installed official cloudflared via Homebrew and added
`demo/start_public.py`, which runs an independent loopback server with an exact
HTTPS public origin through Cloudflare Quick Tunnel. It requires a separate demo
creation code, retained locally with 0600 permissions, while Gemini keys remain
in the inherited process environment. No account, purchase or DNS change was made.
The launcher owns cleanup of its tunnel/server and keeps existing local demo
servers untouched. Restart creates a different hostname; uptime is not guaranteed.

A real public HTTPS fixture round trip verified the creation gate, private
session gate, author review/share, receiver access restrictions and saved evidence
visible to author. CA certificate verification remained enabled; Python's initial
missing system trust bundle was handled using certifi's trusted CA bundle for the
smoke-test client. No SSL checks were disabled. No additional Gemini call, staging,
commit, push or teammate message was performed. Launcher syntax/help checks passed.
The public endpoint is intentionally left running for the user's requested demo.

## 2026-12-20 — Synthetic required-environment-variable case

User requested an example with an environment-variable assumption. Codex authored
examples/demo_cases/environment: an input reader depending on SENSOR_DATA_PATH,
a separate synthetic JSON fixture, local verification script and README. The
script confirmed one record when configured and KeyError when absent, restoring
the named variable afterward. The model input passes the sensitive-file filter.
No Gemini call was made and no AI detection success is claimed yet. This is an
invented demo case, separate from the historical bug evaluation. Human review
and any human-authored test changes remain pending.

### Expanded environment example

User requested a larger file with more than one assumption. Codex expanded
reader.py into a sensor JSON-to-CSV reporting flow and kept the expected
assumptions outside model input. Separate local checks cover the normal flow,
two missing environment variables, missing output directory, null data, timestamp
format/equal endpoints/order, units, single-sample omission, truncation and report
overwrite. Twelve local checks passed. The input passes the sensitive-file filter.
Intentional product choices are documented as questions, not automatically bugs.
No additional Gemini run, detector effectiveness or real-user outcome is claimed.

## 2026-12-24 — Prepare the web demo branch

The user asked Codex to push the web application separately from video and
evaluation materials. The demo includes the team identity selector, named
recipient inbox, session sharing, Markdown preview and source highlighting.
Codex integrated main's writer.mark from PR #33, separating the saved evidence
method from editable text in the form. The frontend test checks that the method
survives refresh, Markdown retains the prefix, and a legacy session without
credentials starts clean and can log in and scan again. Local validation on the
updated branch passed 345 pytest tests and the JavaScript syntax check.
These tests include two simulated browser contexts against a local HTTP server.
They do not establish a real user outcome. No human review is claimed.
