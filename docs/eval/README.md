# 評估證據索引

每一列是一次測試。沒有成功、沒有評分的也列出來。

| 資料夾 | 日期 | 測什麼 | 模型 | 結果 | 誰評分 | 不能說明什麼 |
|---|---|---|---|---|---|---|
| `baseline/` | 2026-11 | 最初 prompt，10 個小案例 | `gemini-3.6-flash` | 只完成 3 案，因 503/504 停止 | — | 不拿來比較 |
| `baseline-flash-lite/` | 2026-11 | 最初 prompt，10 個小案例 | `gemini-3.5-flash-lite` | 找到 6/9 | AI 初評，bonginn 接受 | 案例也用來調整 prompt |
| `revised-flash-lite/` | 2026-11 | 修正後 prompt，同樣 10 案 | `gemini-3.5-flash-lite` | 找到 8/9，noise 從 1 增為 3 | AI 初評，bonginn 接受 | 同上；比較見 `comparison_draft.md` |
| `revised-flash-lite-detector/` | 2026-12-15 | 修正後 prompt 加上 detector 提示 | `gemini-3.5-flash-lite` | 完成 9/10 案（`08_no_mock` 失敗） | **尚未評分** | 目前不能下結論 |
| `real-issues-flash-lite/` | 2026-12-15 | 真實 issue，只跑 drafter | `gemini-3.5-flash-lite` | 找到 2/6 | x85432 | 不是完整流程 |
| `real-issues-cli-flash-lite/` | 2026-12-16 | 真實 issue，完整 `handoff scan` | `gemini-3.5-flash-lite` | **找到 0/6** | x85432 | 6 題是挑選的，不是比例 |
| `real-issues-4-neon/` | 2026-12 | 換模型比較 | `gemini-4-neon` | 7 題全部失敗，額度為 0 | — | 沒有模型品質資料 |
| `real-issues-gemma-4-31b/` | 2026-12-16 | 換模型比較 | `gemma-4-31b-it` | 7 題只完成 1 題（r05） | **尚未評分** | 不能比較兩個模型 |

這些都在測「AI 找不找得到假設」，**不是**「交接有沒有變快或變好」。真人測試的紀錄在 `user_testing/`。

## 沒有上傳的檔案

真實 issue 的逐題 JSON（`real-issues-*/r0*.json`）含有其他專案的完整原始碼，所以不上傳。
每題的輸出項目看 `review.md` 或 `HANDOFF.md`，執行設定看 `run.json` 或 `run.txt`。
要重現的話，用 `scripts/fetch_real_issue_cases.py` 下載當時的檔案，再照 `tests/real_issue_cases/README.md` 執行。
