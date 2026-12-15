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

| 題目 | 算找到 | 不算找到 |
|---|---|---|
| r01 | 指出實際回傳的 `products` 筆數可能和 `resultsPerPage` 不同，或不該用宣稱的筆數當迴圈上限，或 `products[i]` 可能超出範圍 | 只說 API 可能失敗、逾時、被限流 |
| r02 | 指出一次讀取可能拿不到全部 instance（伺服器有每頁上限、不照 `limit`、需要分頁），或 `total` 和 `rows` 不是同一種單位 | 只說 API 可能失敗，或只重述程式已經會丟出的錯誤 |
| r03 | 指出交易對代號不一定是「t + 代號」，有些市場格式不同 | 只說連線會斷、要重連。「訂閱被拒的 error 訊息沒處理」跟這題有關但不算找到，另外記錄 |
| r04 | 指出第一筆 premise 或服務合約不一定是有效的，或順序不保證、需要看狀態 | 只說清單可能是空的或 null（程式已處理） |
| r05 | 指出 `None` 可能代表「已清除」，跳過 `None` 會留下舊值 | 只說欄位可能是 null，沒提到會留下舊值 |
| r06 | 指出回傳順序可能和輸入不同，應該用 `index` 對應（G-1 或 G-2 任一項即可） | 只說批次大小有上限 |
| r07（備用） | 指出沒有時區的時間戳會用執行機器的時區解讀，資料來源的時區可能不同 | 只說時間格式可能解析失敗 |

另外照 `review.md` 的方式，把每個輸出項目標成 `valid_extra`、`noise` 或 `duplicate`，報告時一起寫出亂報的數量。

## 結果怎麼寫

主要結果只算 r01–r06：「Handoff flagged X of 6」。r07 另外寫。不論 X 是多少都照實寫，並附上這個資料夾的連結。

## 限制

- 每題只把有 bug 的檔案交給工具，等於幫它縮小了範圍；實際使用時會掃更多檔案。
- 題目是我們用搜尋挑的，不是隨機抽樣；6 題太少，不能算比例。
- 修正在 2026 年，但這些專案較早的程式碼仍可能出現在模型的訓練資料裡。
- 每題只跑一次（temperature 0）。
- `run_prompt_eval.py` 目前只跑 Handoff 本身；「直接問 AI 一句話」的對照組還要另外加。
