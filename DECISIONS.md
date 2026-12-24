# Decisions Log

## 2026-09-21 — Initial code steward
**What:** 吳弘叡 is the initial code steward for the team.
**Why:** "volunteered"

## 2026-10-25 — Evaluation Design

**What:** Our evaluation compares one variable: receiving engineers
who get the tool's HANDOFF.md versus those who get only the code
and a README. We will recruit 4 participants. We will not treat
familiarity with the author as a variable.

**Why:** Whether the participant has worked with the author is
not the question we want to answer; what we want to learn is
how a handoff with our tool differs from a handoff with only
a README.

## 2026-11-23 — Plan to get the main task running
 
**What:** The first end-to-end version is the thinnest path from input to `HANDOFF.md`,
built at the walking skeleton session on 11/23 (Mon). One piece per person:
 
| # | Piece | Receives | Returns | Owner |
|---|---|---|---|---|
| 1 | CLI + input selection | file/dir paths from the user | list of file paths and their contents | 方騏為 (Cactex) |
| 2 | Mock / fixture detector | file contents | list of `{file, line, snippet, kind}` | 鄧皓澤 (DanielTeng0811) |
| 3 | LLM assumption drafter | detector output (+ optional spec) | list of `{assumption, file, line, category, verify_step}` | 鐘邦郡 (bonginn)  |
| 4 | HANDOFF.md writer | drafter output | `HANDOFF.md` with status `uncertain` on every item | 吳弘叡 (x85432) |
 
"It runs" means: on our sample project, one command produces a `HANDOFF.md` with at least
one item. Pieces 2 and 3 may be faked in the agreed format at first.
 
**Why:** `main` has no executable code yet. Building the thinnest connected path first shows
early whether the pieces fit, and gives every member a first code PR.
 
**Alternative rejected:** Each member builds one module fully before we integrate. Rejected
because we would only find mismatched interfaces at the end.
 
**Led by:** all team members.
 
## 2026-11-23 — Evaluation sample size: 4 participants (supersedes DRAFT_PLAN.md)
 
**What:** We keep the CP1 design: 4 external participants, 2 with code + README and 2 with
code + README + author-reviewed `HANDOFF.md`. `DRAFT_PLAN.md`'s "at least 6" is an earlier draft.
 
**Why:** Agreed in CP1 as realistic to recruit before the final report. Results with 4
people are reported as preliminary.
 
**Alternative rejected:** 6 participants (3 + 3), from the Phase 1 draft.
 
**Led by:** all team members.

## 2026-11-23 — LLM for the drafter: Gemini instead of Claude

**What:** The drafter (③) calls the Gemini API through the `google-genai` SDK. Default model
`gemini-3.6-flash`, overridable with `HANDOFF_MODEL`. The key is read from `GEMINI_API_KEY`
in the environment and never stored in the repo. Output is constrained with Gemini's
structured output (JSON schema), then checked against the input files.

**Why:** Gemini is free and unlimited for our team.

**Alternative rejected:** Claude API with `claude-opus-5-5` and `messages.parse`, as first
planned in docs/CP2_PLAN.md §4 #6.

**Led by:** 鐘邦郡 (bonginn)

**Follow-up:** `handoff/README.md` and `docs/CP2_PLAN.md` still mention Claude / `ANTHROPIC_API_KEY`.
 
## 2026-11-24 — HANDOFF.md format

**What:** HANDOFF.md 是唯一的一份清單：人看、人改，`writer.parse` 也讀它，沒有另外的 JSON。開頭是警語、掃描範圍、狀態統計和涵蓋表（資料邊界 × 7 類，沒檢查的格子標「未檢查」）；每個項目一節；AI 的項目編號 `A-`，人手加的編號 `H-`；`parse` 遇到看不懂或沒填的地方會直接報錯。

**Why:** 兩份檔案會不同步，所以只留一份，讓只有一個檔案在變動。涵蓋表如果只列出找到的項目，全部 verified 時作者會以為交接成功了；把未檢查的格子也列出來，人可以直接看到漏了什麼。

**Alternative rejected:**
- 另外存一份 JSON：會不同步。
- 寬鬆的 parser：沒填的事情會默默帶過去，但交接應該慎重，每件事都要交代清楚。
- 結尾放一題開放問題：沒有特定對象的問題不會有人回答，接收者知道別的雷，可以直接加一個 `H-` 項目。

**Led by:** 吳弘叡 (x85432)

## 2026-11-24 — Re-running scan does not overwrite an existing HANDOFF.md

**What:** HANDOFF.md 已經存在時，`write` 會拒絕，並說出裡面已經有幾項被標記；要覆蓋得加 `--force`，或用 `-o` 換一個檔名。寫檔時先寫進暫存檔，再用 `os.replace` 換上去，失敗也不會留下寫一半的檔案。（實作：33815ac）

**Why:** 直接覆蓋的話，接收者寫好的證據會被蓋掉，所以預設要擋住。

**Alternative rejected:**
- 自動合併新舊兩份：parse 會變得複雜。
- 把檢查放在 `cli.py`：直接呼叫 `writer.write` 的人（例如測試）就擋不到，檔案還是會被覆寫。

**Led by:** 吳弘叡 (x85432)

## 2026-11-24 — What `mark` records, and the evidence rules

**What:** `mark` 會改一個項目的 `status` 和 `evidence`。檔案裡只留最新一次的標記，歷史交給 git 保存，所以標完要 commit HANDOFF.md。標成 `verified` 或 `mismatch` 時，一定要給 `--type` 和證據；如果整段證據只是空話（`ok`、`沒問題`、`確認過`、`LGTM` 等），會被拒絕。CP2 版本的 `--type` 寫在證據前面（例如 `[inspect_sample] …`）。證據的來源和數字是否合理，由 PR reviewer 檢查。存成證據的樣本要去識別化，而且只放節錄。

| `--type` | 來源 | 結果 | 例子 |
|---|---|---|---|
| `ask_owner` | 誰回答（角色或團隊）、何時、在哪裡 | 對方的回答，盡量照原話 | 雲端團隊在 Discord 上回覆，11/26：斷線後資料會一次補傳，最多 2 小時（約 120 筆） |
| `inspect_sample` | 樣本從哪裡來、存在哪裡 | 看到什麼，附上數字 | 11/25 斷線後的樣本（`evidence/A-01.json`）：一次推了 120 筆 |
| `run_check` | 執行的指令和版本 | 指令的輸出 | `pytest tests/test_batch.py`（commit abc123）：120 筆一批時 trend 正確 |

**Why:** 如果證據只寫「確認過」，下一個接手的人沒辦法判斷這個 `verified` 可不可信，所以要在程式裡擋住空話。

**Alternative rejected:**
- 在檔案裡保留每次 mark 的歷史：git 歷史會留著，檔案只留最新的比較好讀。
- 把規則加強成必須含數字、檔名或引號：會讓 `mark` 更麻煩。
- 用 LLM 或小模型判斷證據夠不夠具體：直接排除這條路線，之後也不做。精力要放在操作流暢度，以及交接時會不會讓人 confuse。

**Led by:** 吳弘叡 (x85432)

## 2026-11-24 — The AI may find evidence but never mark an item verified

**What:** AI 可以跑檢查、找證據、記錄證據（狀態維持 `uncertain`），也可以標 `mismatch`；只有人可以標 `verified`。11/24 的做法：標 `verified` 時，`mark` 會先顯示證據，要求在互動式終端機按 `y`。不是在互動式終端機執行就拒絕，`echo y |` 也不算。這個確認步驟在 2026-12-02 拿掉了，見「2026-12-02 — Drop the terminal confirmation」那一條。

**Why:** 如果其實沒問題、AI 卻標成 `mismatch`，我們回頭檢查就會發現沒問題；如果 AI 標成 `verified`，我們會以為沒問題，真正的問題就被忽略了。所以 AI 可以標 `mismatch`，但不能標 `verified`。

**Led by:** 吳弘叡 (x85432)

## 2026-11-24 — Interface change for ④: `force` added, the three fields dropped (updated 2026-12-02)

**What:**
- `writer.write(result, out_path, scope)` 改成 `writer.write(result, out_path, scope, force=False)`，`tests/test_contract.py` 跟著改（33815ac）。Cactex 的 #26 已經在傳 `force=`。
- 原本也提議在 `Assumption` 加上 `evidence_type`、`marked_by`、`marked_at`。2026-12-02 決定三個都不加：證據類型留在證據文字的前綴（`[run_check] …`），誰標的、什麼時候標的交給 git。`models.py` 不用改。

**Why:**
- `force`：有在 Discord 提出，但沒有得到回覆。這個擴充是合理的，所以先實作了。
- 三個欄位：commit 本身就記了誰、什麼時候，歷史交給 git。程式分不出是人還是 AI，多記一個 `marked_by` 也不會讓結果更可信，只是讓檔案多一行。新的 `verified` 規則只在 `mark` 時檢查，讀證據前綴就夠了；有人手改 HANDOFF.md 繞過 `mark` 的話，有獨立欄位也擋不住，最後一樣靠看 diff。

**Alternative rejected:**
- 加上三個欄位（原本的提議）：理由同上，而且改 `models.py` 要跟其他人協調。

**Led by:** 吳弘叡 (x85432)

## 2026-11-29 — Detector: AST analysis with regex fallback

**Decision:** Use AST analysis to detect potential mocks and data entry points in Python files, with regex matching as a fallback for files that fail to parse. Accept some false positives because the results are hints for downstream LLM analysis.

**Why:** AST analysis provides the structure needed to identify loops, decorators, and function bodies. The fallback allows scanning to continue when a file contains syntax errors. The downstream LLM still reads the full files to assess the detected candidates.

**Alternative rejected:** Regex-only detection. It would be simpler, but would lack the structural context needed for several detection rules.

**Led by:** DanielTeng0811.

## 2026-12-02 — Drop the terminal confirmation; `verified` needs evidence others can reproduce

**What:**
- 拿掉標 `verified` 時的互動式終端機檢查和按 `y` 確認。
- `verified` 只接受三種證據：`run_check`、`inspect_sample`，或附上連結的 `ask_owner`。不符合規定時，`mark` 會拒絕。程式只檢查證據裡有沒有連結，不檢查連結的內容。
- 截圖不能拿來標 `verified`，只能附在 `uncertain` 或 `mismatch` 的證據裡當參考。
- 「AI 不可以標 `verified`」仍然是規則，寫在 `AI_GUIDELINES.md`，程式不擋。靠人 commit 時看 diff、PR review 時檢查狀態行。
- 狀態：已經決定；程式（#31）和 `AI_GUIDELINES.md` 都還沒改。

**Why:** 程式沒辦法分辨操作的是人還是 AI：AI 用 pty 包一層，就能繞過互動式終端機的檢查。最後真正擋住的，是人 commit 時看 diff，以及 PR review 時檢查狀態行。而且現在的人很懶惰，就算證據隨便抓，看起來對通常也會直接按 `y`，人是最不可靠的。所以要用更客觀的東西：別人能重現的證據才客觀。

**Alternative rejected:**
- 保留按 `y` 確認：最後也是看 diff，人看起來對就會直接按 `y`。
- `ask_owner` 不附連結也能標 `verified`：只靠人的說法，別人沒辦法自己去看。
- 截圖可以標 `verified`：不知道要怎麼審查截圖的內容。
- 證據規則只寫在規範裡、程式不擋：只寫在規範裡就是交給人檢查，人是最不可靠的。
- 證據可以重現時，就讓 AI 標 `verified`：AI 標錯 `verified`，我們會以為沒問題，真正的問題就被忽略了。

**Led by:** 吳弘叡 (x85432)

## Decisions collected from pull requests

> 2026-12-24 補記。CP2 回饋指出有些決定散在 PR 裡，所以把它們收進來。日期是當時的日期；What、Why 和
> Alternative rejected 整理自各 PR 原文，沒有另外補理由。原文沒寫的就註明沒有記錄。

### 2026-11-23 — Adopt the course PR template (#12)

**What:** Use the course PR template, with our Decision section and a Code steward line added.

**Why:** The course template asks what the AI did and how the change was checked; our old one did not.

**Alternative rejected:** Keeping our Week 3 template; using the course template unchanged, because it has no Decision section.

**Led by:** 鐘邦郡 (bonginn)

### 2026-11-23 — Fix the interface in code first (#13)

**What:** `handoff/models.py` defines the shared formats, each module has stub functions, `handoff/fakes.py` provides fake data, and `tests/test_contract.py` fails if they stop matching.

**Why:** Four of us build in parallel. If each person invents their own formats, the pieces only break when we connect them, which is the same hidden-assumption problem our tool is about.

**Alternative rejected:** Agreeing on formats only in prose, or having one person implement the whole pipeline first.

**Led by:** 吳弘叡 (x85432)

### 2026-11-28 — Default model `gemini-3.5-flash-lite` (#25; updates the 2026-11-23 Gemini entry)

**What:** The default model changes from `gemini-3.6-flash` to `gemini-3.5-flash-lite`.

**Why:** The previous model repeatedly returned 503/504 errors.

**Alternative rejected:** Keep retrying, or mix models within one baseline.

**Led by:** 鐘邦郡 (bonginn)

### 2026-11-29 — Skip a sensitive file whole (#29)

**What:** `filters.py` leaves out the whole file when its name or content looks sensitive, and lists the skipped paths.

**Why:** Partial redaction could leave other sensitive content exposed. Whole-file exclusion also keeps the line numbers of the remaining files correct.

**Alternative rejected:** Redacting only the matching lines.

**Led by:** 方騏為 (Cactex)

### 2026-11-29 — UI for `mark` in Phase 3 (#30)

**What:** Build a UI for `mark` in Phase 3, not in CP2. The evidence rules stay.

**Why:** In user testing, P1 found recording answers with `mark` cumbersome (`docs/design_rationale.md` §6.2, F2).

**Alternative rejected:** Not recorded.

**Status (2026-12-24):** Built as a web interface with an author view and a receiver view, shown in the demo video. PR: [#37](https://github.com/x85432/AI-Intro/pull/37).

**Led by:** 吳弘叡 (x85432)

## Phase 3 decisions

> 2026-12-24 補記，整理方式同上。

### 2026-12-12 — Record missing git metadata as `null` (#32)

**What:** The prompt evaluation runner continues without git. It logs a warning and records `commit` and `dirty_worktree` as `null`. If either git query fails, both are `null`.

**Why:** Evaluation should run in environments without git, and the missing information should stay visible. Using one rule for both fields keeps the fallback simple.

**Alternative rejected:** Failing without git; recording `dirty_worktree` as `false`, which would present an unknown state as clean.

**Led by:** 鐘邦郡 (bonginn)

### 2026-12-14 — Bring `mark` into `main` with a new branch (#33, after CP2 feedback A1 and B4)

**What:** #31 was merged into `x85432-test` by mistake, so `mark` never reached `main`. A new branch cut from `main` merges it, and the README says what was not re-run.

**Why:** 沒有它，`main` 上的 scan → mark 走不完。從 `main` 切分支再合併，diff 只會有 #31 的內容。

**Alternative rejected:** 直接把 `x85432-test` 開 PR 進 `main`，因為它落後 `main` 的 CLI 部分。

**Led by:** 吳弘叡 (x85432)

## 2026-12-16 — Evaluate on real issues, with the full pipeline as the main result

**What:** 用 6 個別人專案裡真的發生過、已經修好的 issue 測試 Handoff，以完整 `handoff scan` 的結果（0/6）作為主要結果。只跑 drafter 的結果（2/6）當作元件結果一起列出。題目和評分規則在執行前就先 commit。（2026-12-24 補記，[#35](https://github.com/x85432/AI-Intro/pull/35)）

**Why:** 當時很難找到真人來測試真實交接，而我們自己出的 10 個小案例也用來調過 prompt。完整流程才是使用者實際會跑的。

**Alternative rejected:** 只報告小案例或只跑 drafter 的結果：兩者都會讓工具看起來比使用者實際得到的更好。

**Limits:** 不能取代 CP1 規劃的真人測試。這裡測的是工具有沒有問到一個已知的差異，不是交接有沒有變快或變安全。6 題是挑選的，各跑一次，由一個人評分，不能當成比例。

**Led by:** 吳弘叡 (x85432)

## 2026-12-24 — Do not publish per-case files that contain other projects' source code

**What:** 真實 issue 的逐題 JSON（`docs/eval/real-issues-*/r0*.json`）不放進 repo。公開的是評分表、產生的 `HANDOFF.md`、執行設定，以及下載原始檔案的腳本 `scripts/fetch_real_issue_cases.py`。（[#35](https://github.com/x85432/AI-Intro/pull/35)）

**Why:** 這些檔案含有其他專案的完整原始碼，各有自己的授權。

**Alternative rejected:** 為了完全透明而公開原始 JSON。

**Cost:** 讀者不能直接看到模型的原始輸出。移除檔案時改寫了兩個 commit，結果檔裡引用的舊編號 `08eab45`、`237a018`，現在是 `7ae222a`、`9a10449`。

**Led by:** 吳弘叡 (x85432)

（以上兩條由 Claude Code 依 #35 的 Decision 欄和評估紀錄整理。）

## 2026-12-24 — Code steward record, by PR

**What:** 整理每個 PR 的 code steward。這份表是 2026-12-24 事後從 GitHub 整理的：「Steward」是 PR 描述「Code steward」欄位寫的人，「實際合併」是 GitHub 記錄按下合併的人。兩者不同時照實並列。

| PR | 作者 | Steward（PR 描述） | 實際合併 | 合併日期 (UTC) |
|---|---|---|---|---|
| [#12](https://github.com/x85432/AI-Intro/pull/12) | bonginn | x85432 | x85432 | 2026-11-23 |
| [#14](https://github.com/x85432/AI-Intro/pull/14) | DanielTeng0811 | x85432 | —（關閉，未合併） | — |
| [#15](https://github.com/x85432/AI-Intro/pull/15) | bonginn | x85432 | Cactex | 2026-11-29 |
| [#21](https://github.com/x85432/AI-Intro/pull/21) | x85432 | bonginn | bonginn | 2026-12-12 |
| [#22](https://github.com/x85432/AI-Intro/pull/22) | x85432 | bonginn | bonginn | 2026-11-28 |
| [#23](https://github.com/x85432/AI-Intro/pull/23) | Cactex | DanielTeng0811 | x85432 | 2026-12-02 |
| [#24](https://github.com/x85432/AI-Intro/pull/24) | x85432 | DanielTeng0811 | DanielTeng0811 | 2026-12-12 |
| [#25](https://github.com/x85432/AI-Intro/pull/25) | bonginn | DanielTeng0811 | x85432 | 2026-12-02 |
| [#26](https://github.com/x85432/AI-Intro/pull/26) | Cactex | bonginn | bonginn | 2026-12-12 |
| [#27](https://github.com/x85432/AI-Intro/pull/27) | DanielTeng0811 | x85432 | x85432 | 2026-11-29 |
| [#28](https://github.com/x85432/AI-Intro/pull/28) | DanielTeng0811 | x85432 | x85432 | 2026-12-12 |
| [#29](https://github.com/x85432/AI-Intro/pull/29) | Cactex | DanielTeng0811 | bonginn | 2026-12-12 |
| [#30](https://github.com/x85432/AI-Intro/pull/30) | x85432 | Cactex | Cactex | 2026-12-12 |
| [#31](https://github.com/x85432/AI-Intro/pull/31) | x85432 | DanielTeng0811 | DanielTeng0811 | 2026-12-12 |
| [#32](https://github.com/x85432/AI-Intro/pull/32) | bonginn | DanielTeng0811 | DanielTeng0811 | 2026-12-12 |
| [#33](https://github.com/x85432/AI-Intro/pull/33) | x85432 | DanielTeng0811 | DanielTeng0811 | 2026-12-14 |
| [#34](https://github.com/x85432/AI-Intro/pull/34) | DanielTeng0811 | Cactex（2026-12-24 由 x85432 改派） | Cactex | 2026-12-24 |
| [#35](https://github.com/x85432/AI-Intro/pull/35) | x85432 | bonginn | bonginn | 2026-12-24 |
| [#36](https://github.com/x85432/AI-Intro/pull/36) | DanielTeng0811 | Cactex | 寫這張表時尚未合併 | — |
| [#37](https://github.com/x85432/AI-Intro/pull/37) | bonginn | DanielTeng0811 | x85432 | 2026-12-24 |
| [#38](https://github.com/x85432/AI-Intro/pull/38) | bonginn | x85432 | 寫這張表時尚未合併 | — |
| [#40](https://github.com/x85432/AI-Intro/pull/40) | Cactex | x85432 | x85432 | 2026-12-24 |

**Why:** CP3 要求每人至少當過兩次 steward，並記在 `DECISIONS.md`；CP2 評語也指出這份紀錄只寫了第一任 steward。所以把散在各 PR 的紀錄整理到一處，並同時列出描述寫的人和實際合併的人，讓讀者自己核對。#34 改派給 Cactex，是因為整理後發現 Cactex 被寫為 steward 的紀錄只有一次。

（這段 Why 由 Claude Code 依上述要求和紀錄整理。）

#1–#11 和 #13 的描述沒有 steward 欄位，只能列出實際合併的人，不能當成 steward 紀錄（#16–#20 是 issue，不是 PR）：

| 實際合併 | PR |
|---|---|
| x85432 | #1、#2、#11、#13 |
| bonginn | #4、#8、#9、#10 |
| Cactex | #5、#6 |
| DanielTeng0811 | #7 |
| 未合併 | #3 |

已合併的 PR 裡（不含寫這張表時還沒合併的 #36、#38），每人被寫為 steward 的次數，以及其中由本人合併的次數：

| 組員 | 被寫為 steward | 其中本人合併 |
|---|---|---|
| 吳弘叡 (x85432) | 5（#12、#15、#27、#28、#40） | 4（#12、#27、#28、#40） |
| 鐘邦郡 (bonginn) | 4（#21、#22、#26、#35） | 4（#21、#22、#26、#35） |
| 鄧皓澤 (DanielTeng0811) | 8（#23、#24、#25、#29、#31、#32、#33、#37） | 4（#24、#31、#32、#33） |
| 方騏為 (Cactex) | 2（#30、#34） | 2（#30、#34） |

## 2026-12-24 — CP3 user test: two participants, receiver asks the environment owner (supersedes the 4-participant design)

**What:** CP3 的真人測試改成 2 位組外受測者（一位作者、一位接收者），取代 2026-11-23 的 4 人對照設計。接收者一開始只看得到程式，由一位組員扮演正式環境負責人，被問到才回答。比較接收者看 `HANDOFF.md` 之前和之後，各問出 6 個事先埋好的差異中的幾個；第二段新增的，分開記是工具列的還是作者補的。材料和計分規則在 `user_testing/cp3_session/`。寫這一條時，真人測試還沒開始。

**Evidence:**
- CP2 評語指出：第二場使用者測試的 spec 含有預期答案，建議找組外的作者和接收者，用保留答案的專案測試。
- 第一版設計一開始就給接收者完整的正式環境說明。AI 預演（Claude Sonnet）中，接收者沒看清單就找到 5/6，看清單後新增 0（`user_testing/cp3_session/ai_rehearsal/`）。
- 改成現在的設計後再做 AI 預演，3 位 AI 接收者第一段問出 5、5、4 個；看清單後共新增 4 個，只請對方再想一次的對照共新增 1 個。每次都新增的溫度單位，是作者 agent 補的項目，不是工具列出的（`user_testing/cp3_session/ai_rehearsal_v2/`）。
- 兩次 AI 預演只用來檢查測試設計，不算使用者測試或成效證據。
- 6 個答案沒有改。計分規則配合新設計，從「找到」改成「問出，或負責人的回答已經講出來」，在真人測試前定好。

**Limits:** 只有一位接收者，沒有「不給清單、只再想一次」的真人對照組，也不能回答交接有沒有變快。

**Alternative rejected:** 一開始就把正式環境說明交給接收者（第一版設計）。

**Why:**
- **為什麼是 2 個人：** 找真人測試很難，到 12/24 截止當天湊不到 4 位組外的人，所以計畫縮成 2 位，最後實際只找到 1 位（見下方補記）。與其為了湊人數而沒有結果，不如用較少的人跑一次作者到接收者的流程，並寫明結果只能算初步觀察。
- **為什麼讓接收者自己問：** 我們的工具不是拿來抓 bug，而是因為真實環境和本地環境有差異，需要把事情問清楚。接收者如果一開始就拿到完整說明，測到的是他會不會逐行對照，不是清單能不能幫他想到該問什麼。

（這段 Why 由 Claude Code 依 x85432 在 12/15、12/16、12/24 對話中的說法和上面的證據整理。）

**實際執行（2026-12-24 補記，和上面的計畫不同）：**
- 實際上只找到 1 位組外的人願意幫忙測試，由對方擔任接收者，不是計畫的 2 位。作者由組員 bonginn 扮演，正式環境負責人由組員 x85432 扮演。
- `scan` 由 x85432 執行。作者 bonginn 看過清單的 3 個項目，沒有意見，所以交給接收者的清單和 AI 草稿相同（原記為沒有測到作者審清單，2026-12-24 依 x85432 說明更正）。這場沒有測到作者自己執行工具，也沒有作者修改清單的資料。
- 接收者使用我們準備的 AI 環境協助：依主持人的提示下 prompt，決定保留哪些項目，由 AI 找證據並整理成文件。開放使用 AI 有兩個原因：可以用 AI，對方比較願意參加；也比較貼近現在的開發情境。原本的流程沒有寫這一點，結果只能算「人加 AI」的表現。
- 初評：第一段問出 4/6，第二段多問出 1 個（缺值，來自工具列的 A-01）。Cactex 之後獨立評分，總數相同，G-1 判為「無法判斷」（`user_testing/cp3_session/results/scoring_Cactex.md`）；還缺第二位組員的獨立評分。
- 記錄在 `user_testing/cp3_session/results/receiver_record.md`。

（這段補記由 Claude Code 依 x85432 的說明和測試檔案整理。）

**Led by:** 吳弘叡 (x85432)
