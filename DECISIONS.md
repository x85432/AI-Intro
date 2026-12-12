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
