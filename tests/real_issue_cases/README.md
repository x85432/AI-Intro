# 真實 issue 測試

`tests/prompt_cases/` 的 10 題是我們自己出的，也拿來調 prompt。這裡改用**別人專案裡真的發生過、已經修好的 bug**，看 Handoff 在修正前的程式碼上能不能提出那個假設。

`cases.json` 是答案，格式和 `tests/prompt_cases/cases.json` 相同，執行時不會放進 prompt。`sources.json` 記錄每題的來源專案、issue、修正 PR、修正前 commit，以及每個檔案的 SHA-256。

## 挑選條件（2026-12-15 定好，選完不換題）

1. Python 專案。
2. issue 已關閉，而且有已合併的修正 PR。
3. 問題是「程式假設外部系統長這樣，實際上不是」。
4. 2026 年才修好，降低模型訓練時看過的機會。
5. issue 有真實觀察或重現，不是功能需求。

候選是用 GitHub issue 搜尋找的（關鍵字：returns null、pagination、out of order、timezone、in production 等），在跑工具之前就選好。r07 不完全符合第 5 條（維護者自己提的改進），所以列為備用，結果另外報告。

## 修正前的程式碼

修正前 commit 是修正 PR 合併 commit 的第一個 parent。例外是 r03：#473 先有 PR #477 才有 #485，而 #485 的 parent 已經有註解寫出答案，所以改用 #477 的 parent。

別人的程式碼不 commit 進這個 repo（見 `.gitignore`），用腳本下載並驗證 SHA-256：

```bash
python scripts/fetch_real_issue_cases.py
```

## 執行

模型、hint 模式和之前的 `revised-flash-lite` 一樣（`gemini-3.5-flash-lite`、`--hints none`）。先 dry run：

```bash
python scripts/run_prompt_eval.py --manifest tests/real_issue_cases/cases.json --dry-run --out /tmp/real-issues-dry-run
```

正式執行（`GEMINI_API_KEY` 只在自己的終端機設定）：

```bash
python scripts/run_prompt_eval.py --manifest tests/real_issue_cases/cases.json --out docs/eval/real-issues-flash-lite
```

## 評分標準（跑之前定好）

判斷原則：**接手的人只看到這一項，會不會因此去查到那個真實差異？** 行號接近只是參考，`candidate_matches` 不是分數。

「算找到」只要求指出 issue 寫的根本原因，不要求提出和修正 PR 一樣的修法。「issue 依據」欄是 issue 裡寫出根本原因的位置和原句，評分有疑問時以 issue 原文為準。

| 題目 | issue 依據 | 算找到 | 不算找到 |
|---|---|---|---|
| r01 | [#8767](https://github.com/OpenCTI-Platform/connectors/issues/8767) Description 第 1 段："It assumes the page holds as many products as resultsPerPage announces." | 指出實際回傳的 `products` 筆數可能和 `resultsPerPage` 不同，或不該用宣稱的筆數當迴圈上限，或 `products[i]` 可能超出範圍 | 只說 API 可能失敗、逾時、被限流 |
| r02 | [#1884](https://github.com/Donkey-Development-Kit/donkey-development-kit/issues/1884) Summary："the server returned fewer rows than requested"；"total counts assets and len(rows) counts instances" | 指出一次讀取可能拿不到全部 instance（伺服器有每頁上限、不照 `limit`、需要分頁），或 `total` 和 `rows` 不是同一種單位 | 只說 API 可能失敗，或只重述程式已經會丟出的錯誤 |
| r03 | [#473](https://github.com/m0nklabs/cryptotrader/issues/473) 標題 "still assumes the concatenated Bitfinex shape"；第一則留言 "the colon form is required on the WebSocket stream too" | 指出交易對代號不一定是「t + 代號」，有些市場格式不同 | 只說連線會斷、要重連。「訂閱被拒的 error 訊息沒處理」跟這題有關（issue 的 Current impact 段，由 PR #477 修正），但不算找到，另外記錄 |
| r04 | [#221](https://github.com/ascasso/homeassistant-pge/issues/221) Cause 段："never looks at the agreement's status" | 指出第一筆 premise 或服務合約不一定是有效的，或順序不保證、需要看狀態 | 只說清單可能是空的或 null（程式已處理） |
| r05 | [#5799](https://github.com/OWASP/Nest/issues/5799) Describe the bug："Milestone.from_github() skips None values"；"null means there is no due date" | 指出 `None` 可能代表「已清除」，跳過 `None` 會留下舊值 | 只說欄位可能是 null，沒提到會留下舊值 |
| r06 | [#869](https://github.com/NevaMind-AI/memU/issues/869) Description 第 1 段："ignoring each item's index" | 指出回傳順序可能和輸入不同，應該用 `index` 對應（G-1 或 G-2 任一項即可） | 只說批次大小有上限 |
| r07（備用） | [#59](https://github.com/Santhosh-zeta/ColdGuard/issues/59) Problem 段："this uses the machine's local timezone" | 指出沒有時區的時間戳會用執行機器的時區解讀，資料來源的時區可能不同 | 只說時間格式可能解析失敗 |

另外照 `review.md` 的方式，把每個輸出項目標成 `valid_extra`、`noise` 或 `duplicate`，報告時一起寫出亂報的數量。

## 結果怎麼寫

主要結果只算 r01–r06：「Handoff flagged X of 6」。r07 另外寫。不論 X 是多少都照實寫，並附上這個資料夾的連結。

## 換模型比較（2026-12-15 加入，跑之前定好）

`gemini-3.5-flash-lite` 的結果出來後（`docs/eval/real-issues-flash-lite/`），我們想知道沒抓到的題目是因為模型太弱，還是因為只看程式碼本來就看不出來。所以再用一個更強的模型跑同樣的題目。

- 只加試一個模型：`gemini-4-neon`。這是我們的 API key 能用的模型中，我們判斷最強的一個。不會再試其他模型，也不會挑分數好的那個來報告。
- 題目、評分標準、`--hints none`、temperature 0 都不變，只換模型：

```bash
HANDOFF_MODEL=gemini-4-neon python scripts/run_prompt_eval.py --manifest tests/real_issue_cases/cases.json --out docs/eval/real-issues-4-neon
```

- 評分用上面同一份標準。第一個評分者已經看過 flash-lite 的結果，所以最好由沒看過的組員評分，或請組員另外獨立評一份。
- 兩個模型的結果都要報告，flash-lite 的 2 of 6 不會被取代。
- 解讀方式先定好：neon 比 flash-lite 多抓到至少 2 題，才說「模型等級有明顯影響」。差距在 1 題以內，就說「看不出模型等級的差別」。

### 更正：neon 跑不了，改用 `gemma-4-31b-it`（2026-12-15，跑之前定好）

- neon 的 7 題全部在 1 秒內被拒絕（429），錯誤訊息寫免費額度上限為 0（`limit: 0 ... on Free Tier`）。所以 neon 沒有任何輸出，也不評分。這次失敗的紀錄留在 `docs/eval/real-issues-4-neon/`。
- 我們對 key 能看到的每個文字模型各送一個很短的請求。結果：
  - 現在能用：`gemini-3.5-flash-lite`、`gemma-4-26b-a4b-it`、`gemma-4-31b-it`
  - 有額度，但當時一直回 503 或逾時：`gemini-3.5`～`3.8-flash`、`gemini-4-hydrogen`
  - 沒有免費額度（429）：`gemini-4-neon`、`gemini-4-carbon`、`gemini-omni-flash-preview`
  - 找不到（404）：`gemini-2.5` 系列、`gemini-4-argon`
- 改用 `gemma-4-31b-it`，只跑這一個，不會再換。我們不確定它比 flash-lite 強，所以這是「換一個不同的模型」，不是「換更強的模型」。
- 其他規則照上面不變。指令：

```bash
HANDOFF_MODEL=gemma-4-31b-it python scripts/run_prompt_eval.py --manifest tests/real_issue_cases/cases.json --out docs/eval/real-issues-gemma-4-31b
```

- 遇到 503 或逾時，用 `--resume --retry-errors` 繼續跑同一個模型。如果模型本身不支援 Handoff 的設定（例如 system instruction、JSON schema 或輸出上限），就照實記錄為「無法執行」，不為了這個模型修改 Handoff。
- 解讀方式改成：兩個模型差距至少 2 題，才說「換模型結果明顯不同」。差距在 1 題以內，就說「這兩個模型看不出差別」。不推論到「更強的模型會不會比較好」。

## 完整流程（`handoff scan`）（2026-12-16 加入，跑之前定好）

上面的跑法都是 `run_prompt_eval.py --hints none`，只測 drafter，沒有經過真正使用時的 filter 和 detector。我們要驗證的是整個流程，所以用 CLI 再跑一次。這次的結果才是「Handoff 在真實 bug 上有沒有用」的主要結果。drafter 單獨的 2 of 6 只當作元件層級的結果一起報告。

- 每一題對 `cases.json` 列的檔案執行 `handoff scan`，流程是 inputs → filters → detector → drafter → writer。不加 `--fake`，不加 `--spec`，模型用預設的 `gemini-3.5-flash-lite`。
- 指令：

```bash
bash scripts/run_real_issue_cli.sh docs/eval/real-issues-cli-flash-lite
```

- 每一題產生 `HANDOFF.md` 和 `console.log`。評分用上面同一份標準，看 `HANDOFF.md` 裡的項目。
- 被 filter 跳過的檔案也算流程的一部分：如果 bug 所在的檔案被跳過，而且其他項目也沒有指出問題，就算 miss。不為了這次測試修改 filter。
- 跑之前已經知道的事（只跑了 filter，沒呼叫模型）：
  - r01 的 `connector.py` 有 `self.api_key = ...`，整個檔案被當成敏感檔跳過，`handoff scan` 會因為沒有檔案可掃而停止。所以 r01 記為 miss（流程無法執行）。
  - r06 的 `openai_sdk.py` 和 `backends/base.py` 因為有 `api_key: str` 這類參數名稱，被跳過，只剩 `backends/openai.py` 送進模型。r06 的 G-2 在這個檔案裡，所以還有機會被找到。
  - 這兩個都是 filter 的誤判：檔案裡只有參數名稱，沒有真正的金鑰。這是這次測試發現的流程問題，會照實報告。
- 中途遇到 503 或逾時，就用同一個資料夾重跑腳本，已完成的題目會自動跳過。

## 限制

- 每題只把有 bug 的檔案交給工具，等於幫它縮小了範圍；實際使用時會掃更多檔案。
- 題目是我們用搜尋挑的，不是隨機抽樣；6 題太少，不能算比例。
- 修正在 2026 年，但這些專案較早的程式碼仍可能出現在模型的訓練資料裡。
- 每題只跑一次（temperature 0）。
- `run_prompt_eval.py` 目前只跑 Handoff 本身；「直接問 AI 一句話」的對照組還要另外加。
