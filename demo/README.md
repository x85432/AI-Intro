# Handoff interactive demo

A handoff workspace with a Python backend, real Gemini or fixed fixture output,
and shared receiver links. Start with `python3 demo/server.py` for the full flow.
Opening index.html directly provides only the standalone offline simulation.
The offline-only walkthrough below is distinct from the connected/shared modes.

## Offline-only preview

Open `demo/index.html` in a browser. No installation, build step, or API key is
needed. Alternatively, from the repository root:

```bash
python3 -m http.server 8765 --bind 127.0.0.1 --directory demo
```

Then visit <http://127.0.0.1:8765>. Stop the server with Ctrl+C.

## Suggested walkthrough

The page shows a five-chapter progress bar and a **目前操作與下一步** card. Its
button changes with the current role and progress. Follow it to start or resume
the demonstration; returning to the workspace does not clear saved results.

1. Compare the single-observation fixture with the receiver's 120-record batch.
   Select either payload and click **模擬執行** to demonstrate the mismatch.
2. As **開發者 A**, click **模擬掃描並產生草稿**. The four items are predefined
   examples, not live AI output.
3. Read the source references. Select A-04, remove the false positive, and supply
   a reason. Review and retain the remaining items. You can edit them or add an
   item; manually added items use H-01, H-02, etc.
4. Click **交給接收者**. As **接收者 B**, select each result, enter evidence and a
   source, and save it. **載入合成樣本證據** only fills the evidence text: a human
   still chooses and saves the status. A-01 and A-02 demonstrate mismatches.
5. Open **交接文件** or click **查看交接文件** and download the current Markdown.
   Uncertain and mismatched items remain unresolved; export does not verify them.
6. Use **操作紀錄** to see the actions taken during this demonstration.

For the failure path, restart, select **API 逾時** before scanning, and observe
that no partial checklist is created. The guide offers **重試正常回應** to retry.

The receiver form separates status, verification method, and evidence into
three numbered steps. **證據可以怎麼寫？** shows a synthetic example. Loading
sample evidence never chooses a status or saves the item. Recorded evidence is
counted separately from whether its status is verified: an item can explicitly
remain uncertain. After saving, the guide points to the next unrecorded item.

## Files

- `index.html`: document shell, referencing the two adjacent files.
- `styles.css`: layout, type, components and responsive styles.
- `app.js`: synthetic fixtures, state, guidance, interactions and export.

Keep these three files together when sharing or opening the demo. There are no
external fonts, packages, build dependencies or API requests.

## Offline-only limits

- Both roles operate on the same page. There is no cross-device collaboration or
  synchronization between open tabs. The state persists in this browser's
  localStorage when supported; otherwise it lasts until the page closes.
- Editing an item invalidates its previous verification. The author must review
  it again and hand it back to the receiver. Existing IDs remain stable; this
  represents review of a draft, not the drafter's invalid-item renumbering.
- Batch data contains exactly 120 generated records, with `value: null` in the
  17th record. These numbers are scenario settings, not observed user outcomes.
- The Python source can be downloaded, but the page does not execute Python.
  The displayed integration outcome follows predefined JavaScript behavior.
- The exported `HANDOFF_demo.md` includes demo-specific fields and disclosures;
  it is not promised to round-trip through the production writer/parser.
- This page is not evidence that main's pipeline runs, that a real LLM found
  these items, or that the tool improves collaboration. Use actual evaluation
  results in the CP3 report and final demo video.

The page loads only its adjacent CSS/JavaScript files. Use **重新開始展示** to
clear its saved state. Downloaded files are not deleted.

## Connected Python mode (2026-12-14)

From the repository root, install `requirements.txt`, then run:

```bash
python3 demo/server.py
```

Open **http://127.0.0.1:8765**. This replaces the static `http.server` command;
stop any older server using that port first.

The connection panel distinguishes:

- **內建測試輸出**: materialize the shared `FAKE_FILES`, then run actual
  `inputs.collect → filters.split_sensitive → detector.detect → drafter.draft(fake=True)
  → writer.write → writer.parse`. Model output is fixed; it is not Gemini evidence.
- **Gemini 真實模型**: use selected text files, or the built-in files if none were
  selected, and call the real drafter. Set `GEMINI_API_KEY` (or `GOOGLE_API_KEY`)
  in the server process environment before starting. No key is entered in the UI.
  `HANDOFF_MODEL` optionally selects the model. Self-selected files require this
  mode because fixed test output cannot describe arbitrary uploaded sources.

Source filenames must be relative and uploads are limited to 100 files, 1 MiB
per file and 4 MB per request. Sensitive files are filtered before drafting;
these are heuristic checks, not a guarantee that every possible secret is found.
Only upload files you intend to send to Gemini. Files stay in the configured persistent local
workspace; no source is executed. The integration-failure example separately
runs a fixed Python consumer on synthetic payloads, never uploaded code.

Author edits/removals/new items are persisted through the real writer. Changes
to an item's assumption/source/question invalidate previous verification.
Receiver saves call `writer.mark`; unknown IDs, invalid states and empty evidence
are refused without modifying the file. The output view/download uses actual
server-generated HANDOFF.md, readable by `writer.parse`; UI removal/event records
are appended outside the strict items section. Shared receiver links now connect another browser to the same record; the
standalone offline mode still switches roles within one page. These links grant
access by possession, not by a signed-in or verified personal identity.

Sessions survive server restarts when the same data directory is retained.
Download a copy as needed; removing that directory removes the saved sessions. Standalone file opening still offers
only the original offline simulation. Live Gemini calls require a working key,
network access and model availability; a failed call does not fabricate a draft.

The output screen defaults to **排版預覽** for headings, notices, coverage tables,
item fields, lists and code. **Markdown 原始碼** shows the exact underlying text.
Copy/download still use that text unchanged. Raw HTML is displayed as text;
remote images and executable markup are not loaded. This small renderer covers
writer output rather than every Markdown extension.

Live UI scans retry an HTTP 503 response once after a short jittered delay (two
attempts maximum). Other failures return immediately with a safe reason. This
adapter retry does not change prompt-evaluation runs. Failed scans keep filtered
input filenames/text and detector hints visible, so uploaded files are not
confused with the built-in example. A retry cannot guarantee service recovery.

Item source references default to a context window around the cited line, with
an amber line highlight. **查看完整檔案** expands the full source in a bounded
scroll area positioned near that line; **只看附近行數** restores the context.
The highlight marks the draft's reference, which a human must still check.


## Shared handoff links (2026-12-20)

### Two browsers on one computer

1. Run `python3 demo/server.py` and open http://127.0.0.1:8765.
2. Choose a Group 23 demo account in **登入**, then scan the input.
3. After the scan, choose the intended receiver from **交接給**. Review every
   retained item, then send the handoff. The server puts an in-app notification
   in that member's inbox.
4. The receiver signs in and opens **通知**. The assigned checklist opens in
   their workspace; they can save status and evidence, but cannot edit author
   items or send another handoff.
5. A sees the result within approximately five seconds while idle, or clicks
   **更新共用資料**. Both can export the updated HANDOFF.md.

The share button remains unavailable until all retained items are reviewed.
Author edits return the checklist to review; receiver writes are suspended until
A finishes review and shares again. The existing receiver URL then works again.
Each write carries a revision: stale writes receive HTTP 409, never silently
replace a newer result. Unsaved evidence pauses polling and navigation. On a
conflict, copy your input if needed, discard the local draft and update, then
re-enter evidence against the current item.

Use separate tabs for the two roles. Login and active workspace state use
sessionStorage. **登出** revokes the current login on the updated server and
clears the visible workspace. The tab keeps an author reference for reopening
the last draft after signing back in as that member. Logout does not delete
the handoff or revoke existing invitation links. Restart older Python servers
to enable server-side logout.

Users sign in by choosing a Group 23 display identity and entering the demo
access code when the server requires it. This is a demo account picker, not
school or GitHub SSO; anyone who knows the shared code can claim any listed
name. Login tokens are stored in that browser and in the protected demo data
folder. Sending a handoff creates a persistent in-app notification for the
selected member, even if they are offline; the inbox polls every five seconds
while the app is open. The receiver notification includes an invite token that
is only returned to that member identity. The author can copy the invite link
as a backup. Treat invite links as credentials: anyone holding one can act as
that receiver. Notifications and tokens do not expire automatically; there is
no self-service revocation UI. Notifications are inside this app and do not
send email, SMS or chat messages.

### Two computers on the same trusted network

A 127.0.0.1 link works only on the computer running the server. For another
computer, set an origin reachable by both computers (replace the example address
with the server laptop's LAN address), then start one server:

```bash
read -rs "HANDOFF_CREATE_KEY?Choose a demo access code (hidden): "
export HANDOFF_CREATE_KEY
python3 demo/server.py --host 0.0.0.0 --public-origin http://192.168.1.20:8765
```

Open **that exact network URL** on both computers. The author enters the demo
access code via **輸入存取碼** before scanning. It is distinct from GEMINI_API_KEY;
never enter a Gemini key into the website. Receiver links do not need the
creation code. Plain HTTP is for a trusted local demonstration with non-sensitive
fixtures only; use HTTPS for a remotely hosted site.

### Hosted server configuration

This change does not deploy a website. A host/reverse proxy must route the page
and /api to this single Python process, with an exact HTTPS public origin:

```bash
python3 demo/server.py --host 0.0.0.0 --port 8765 \
  --public-origin https://your-demo.example \
  --data-dir /persistent-volume/handoff
```

Set HANDOFF_CREATE_KEY and (for live generation) GEMINI_API_KEY or GOOGLE_API_KEY
in the server environment. Set HANDOFF_MODEL if needed. Network binding or a
remote public origin requires the creation code. It gates scan/integration calls
so a receiver URL alone does not grant access to spend the Gemini key. No CORS is
provided; the reverse proxy must preserve the configured Host, and browser Origin
must match. HTTP health/static requests also require that configured Host.

The default data directory is `.handoff-demo-data/` at the repository root and is
ignored by Git. Keep it on a persistent volume if hosted. Session JSON is the
atomic committed record; Markdown and filtered source information are retained
with it. Do not publish the data directory through a static file server. The
Python static handler only serves index.html, app.js and styles.css.

This is a bounded team demo, not a multi-tenant service: use one process with one
storage directory. Demo identities are name selections protected by one shared
creation code, not individually verified accounts. Login and invite tokens have
no automatic expiry; there is no automatic storage cleanup or distributed lock.
A server filesystem failure can still interrupt a write. Fixed fixture mode
never calls Gemini, while service outages in live mode still prevent draft
creation. Sharing does not solve model availability.

### Checks

`pytest tests/test_demo_backend.py tests/test_demo_sharing.py` checks the real
pipeline, persistence, access limits, review-before-share, stale-write conflicts,
and two separate frontend VM contexts connected to a real local HTTP server.
The VM test uses minimal DOM doubles; it is not a browser rendering test. Node is
required for that test; it skips explicitly if Node is unavailable.

## Temporary public HTTPS URL

Install the official Cloudflare tunnel client once (`brew install cloudflared`).
Then, from the same terminal where the Gemini environment variables are set:

```bash
HANDOFF_MODEL=gemini-3.1-flash-lite python3 demo/start_public.py
```

The launcher starts an independent loopback server on port 8877 and a temporary
Cloudflare Quick Tunnel. It prints the public HTTPS URL and the local path to the
demo access code, not the code or Gemini key itself. If HANDOFF_CREATE_KEY is
set, it uses that value; otherwise it reuses or generates a code in
`.handoff-demo-data/demo-access-code.txt` (permissions 0600). Open that file locally
and enter the code in the Group 23 demo login. Team members need it once to sign
in and receive in-app notifications. A backup invite link can still open only
the assigned handoff without the creation code.

Use --port to choose another free local port, or --data-dir for another persistent
folder. The launcher writes runtime metadata to public-demo.json and tunnel logs
to tunnel.log inside that ignored data folder. These files are not served publicly.
Ctrl+C stops the server and tunnel. Keep the computer awake and connected; restarting
the tunnel changes its public hostname. Existing handoff data survives, but links
using the old hostname must be shared again at the new origin. The hostname is
for temporary demonstrations, not an always-on deployment or uptime guarantee.

An earlier 2026-12-20 public HTTPS smoke test passed author login, fixture scan,
review, named assignment and receiver access before the in-app inbox was added.
After inbox changes, the temporary Quick Tunnel returned Cloudflare error 1033,
so public inbox delivery has not been confirmed. Local HTTP integration tests
cover the updated inbox and notification-open flow.
