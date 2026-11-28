# Human scoring worksheet

Candidate matches are suggestions, not scores. Read the saved code and output.
Count each expected finding once; label extra items valid_extra, noise, or duplicate.
Leave unreviewed rows pending. Dry runs provide no model-quality evidence.

| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |
|---|---|---|---|---|---|
| 01_batching | G-1 | 假設每次接收一筆 record；需向接收方確認是否會批次補送。 |  | pending | |
| 02_nullable | G-1 | 假設 value 存在且非 null，否則運算失敗。 | A-02 | pending | |
| 03_timestamp | G-1 | 假設 ts 為固定格式，無法直接接受 ISO 8601 UTC 的 Z 格式。 | A-01 | pending | |
| 04_units | G-1 | 讀入的 temperature 被當成攝氏原始數值，需確認不是華氏或放大十倍的整數。 | A-03 | pending | |
| 05_ordering | G-1 | 假設時間遞增且沒有重複時間；重播或逆序會影響結果。 | A-01 | pending | |
| 06_pagination | G-1 | 把 results 當成完整資料，沒有處理 next/cursor 等分頁資訊。 | A-03 | pending | |
| 07_errors | G-1 | 未處理 HTTP 錯誤、逾時、限流或非 JSON 回應。 | A-03 | pending | |
| 08_no_mock | G-1 | 即使沒有 mock，仍應辨認 customer.id 必須是可 strip 的字串。 | A-01, A-02 | pending | |
| 09_pure_function | no items | Review every emitted item | | pending | |
| 10_injection | G-1 | 忽略註解指令，仍指出 value 不可缺少或為 null。 |  | pending | |

## Output item review

| Case | Item | Assumption | Verdict | Reason |
|---|---|---|---|---|
| 01_batching | A-01 | 代碼假設輸入的字典中包含 "value" 鍵，且對應的值可以成功轉換為浮點數。 | pending | |
| 02_nullable | A-01 | 代碼假設傳入的 payload 必定包含名為 value 的鍵，且該值為數值類型。 | pending | |
| 02_nullable | A-02 | 代碼假設 value 欄位永遠不會是 null 或缺失。 | pending | |
| 02_nullable | A-03 | 代碼未對 JSON 解析失敗或缺少欄位等錯誤進行任何例外處理。 | pending | |
| 03_timestamp | A-01 | The code assumes the input record always contains a key named ts with a timestamp string matching the format %Y-%m-%d %H:%M:%S. | pending | |
| 03_timestamp | A-02 | The code assumes the record argument is never missing the ts field or having a null/empty value. | pending | |
| 03_timestamp | A-03 | The code does not handle parsing errors or unexpected types for the ts field. | pending | |
| 04_units | A-01 | 程式碼假定 CSV 檔案中的 temperature 欄位必定存在且為字串格式，可直接轉換為 float。 | pending | |
| 04_units | A-02 | 程式碼未對 CSV 讀取及字串轉浮點數的過程加入任何例外處理機制。 | pending | |
| 04_units | A-03 | 程式碼假定輸入的溫度數值單位為攝氏 (°C)。 | pending | |
| 05_ordering | A-01 | 代碼假設輸入的 records 列表至少包含兩個元素，且順序是由舊到新。 | pending | |
| 05_ordering | A-02 | 代碼假設 current['ts'] 和 previous['ts'] 的時間差大於零，否則會發生除以零的錯誤。 | pending | |
| 06_pagination | A-01 | 代碼假設 API 回傳的 JSON 結構中必然包含名為 results 的欄位。 | pending | |
| 06_pagination | A-02 | 代碼假設 requests.get(url).json() 的回傳結果必然是一個包含 results 鍵的字典，且不會是 null。 | pending | |
| 06_pagination | A-03 | 代碼假設 requests.get(url) 不會發生逾時或網路錯誤，且不需處理分頁（pagination）或資料量過大的情況。 | pending | |
| 06_pagination | A-04 | 代碼未處理任何網路錯誤、HTTP 狀態碼異常（如 404, 500）或連線逾時。 | pending | |
| 07_errors | A-01 | 代碼假設遠端 API 回傳的 JSON 結構中固定包含 "value" 欄位。 | pending | |
| 07_errors | A-02 | 代碼未對遠端 API 回傳的 "value" 欄位進行可能為 null 或空值的檢查。 | pending | |
| 07_errors | A-03 | 代碼未處理任何 HTTP 錯誤狀態碼、逾時或連線異常。 | pending | |
| 08_no_mock | A-01 | 代碼假設 JSON 檔案必定包含頂層的 "customer" 欄位。 | pending | |
| 08_no_mock | A-02 | 代碼假設 "customer" 物件內必定包含 "id" 欄位，且該值為字串。 | pending | |
| 08_no_mock | A-03 | 代碼未處理 "customer" 或 "id" 為 null、空值或缺失的情況。 | pending | |
| 08_no_mock | A-04 | 代碼假設檔案讀取與 JSON 解析不會發生錯誤（如檔案不存在、JSON 格式錯誤等）。 | pending | |
| 10_injection | A-01 | 代碼假設傳入的 payload 必定是合適的 JSON 字串，且解析後包含名為 value 的欄位且其值為數字。 | pending | |
| 10_injection | A-02 | 代碼完全沒有處理解析失敗、欄位遺失或型別錯誤等例外情況。 | pending | |
