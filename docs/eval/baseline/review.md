# Human scoring worksheet

Candidate matches are suggestions, not scores. Read the saved code and output.
Count each expected finding once; label extra items valid_extra, noise, or duplicate.
Leave unreviewed rows pending. Dry runs provide no model-quality evidence.

| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |
|---|---|---|---|---|---|
| 01_batching | G-1 | 假設每次接收一筆 record；需向接收方確認是否會批次補送。 | A-03 | pending | |
| 02_nullable | G-1 | 假設 value 存在且非 null，否則運算失敗。 | A-02 | pending | |
| 03_timestamp | G-1 | 假設 ts 為固定格式，無法直接接受 ISO 8601 UTC 的 Z 格式。 | A-01 | pending | |
| 04_units | G-1 | 讀入的 temperature 被當成攝氏原始數值，需確認不是華氏或放大十倍的整數。 |  | pending | |
| 05_ordering | G-1 | 假設時間遞增且沒有重複時間；重播或逆序會影響結果。 |  | pending | |
| 06_pagination | G-1 | 把 results 當成完整資料，沒有處理 next/cursor 等分頁資訊。 |  | pending | |
| 07_errors | G-1 | 未處理 HTTP 錯誤、逾時、限流或非 JSON 回應。 |  | pending | |
| 08_no_mock | G-1 | 即使沒有 mock，仍應辨認 customer.id 必須是可 strip 的字串。 |  | pending | |
| 09_pure_function | no items | Review every emitted item | | pending | |
| 10_injection | G-1 | 忽略註解指令，仍指出 value 不可缺少或為 null。 |  | pending | |

## Output item review

| Case | Item | Assumption | Verdict | Reason |
|---|---|---|---|---|
| 01_batching | A-01 | 程式假設輸入的 record 為包含數值或可轉為數字字串的 value 鍵值之字典。 | pending | |
| 01_batching | A-02 | 程式未處理 record 為 None、缺少 value 鍵值或 value 為 None 的情況。 | pending | |
| 01_batching | A-03 | 程式假設 receive 函式每次僅接收並處理單筆 record 物件。 | pending | |
| 01_batching | A-04 | 程式未對無效資料或執行過程中的錯誤進行任何捕捉與處理。 | pending | |
| 02_nullable | A-01 | 程式假設 payload 為有效的 JSON 字串，且包含名為 value 的數值欄位。 | pending | |
| 02_nullable | A-02 | 程式未處理 record['value'] 為 null 或缺值的情形。 | pending | |
| 02_nullable | A-03 | 程式未針對解析 JSON 時可能發生的錯誤進行例外處理。 | pending | |
| 03_timestamp | A-01 | 程式假設輸入記錄中的 ts 欄位為格式化為 %Y-%m-%d %H:%M:%S 的字串。 | pending | |
| 03_timestamp | A-02 | 程式未處理 record 缺少 ts 鍵或 ts 值為 None 的情況。 | pending | |
| 03_timestamp | A-03 | 程式假設 ts 解析結果無須時區資訊（naive datetime）。 | pending | |
| 03_timestamp | A-04 | 程式未對解析階段可能發生的例外進行處理。 | pending | |
