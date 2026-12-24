# HANDOFF.md

> **AI 草擬，可能不完整。** 以下項目由 AI 根據程式碼列出，可能漏掉，也可能有錯。
> 作者請審過一遍，刪掉不對的、補上漏掉的；接收者請逐項驗證。名詞定義和證據規範在文末附錄。

- 掃描範圍：project/simulator.py、project/trend.py
- 狀態：uncertain 4｜verified 0｜mismatch 0

## 涵蓋表

怎麼看這張表：每一列是資料進入程式的一個位置，每一欄是一類可能出錯的假設（類別說明見附錄）。

- `A-01`：找到一個假設，詳細內容在下方同編號的項目
- `沒有處理（A-03）`：程式完全沒處理這類情況，詳細內容在該項目
- `檢查過，沒發現`：AI 檢查過這一格，沒找到假設，但不代表一定沒有
- `未檢查`：這一格沒被檢查過，是涵蓋的缺口，請自己看一下

| 資料邊界 | format | null | units_sign | timing_batching | ordering | volume | errors |
|---|---|---|---|---|---|---|---|
| project/simulator.py:8 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 |
| project/simulator.py:10 | A-02 | 沒有處理（A-01） | 檢查過，沒發現 | A-04 | A-03 | 檢查過，沒發現 | 檢查過，沒發現 |

## 項目

### A-01 · null · project/trend.py:15

**我的假設**：The code assumes every input record contains the 'ts' and 'value' fields with non-null values.

**問題**：Does the real environment always provide non-null 'ts' and 'value' fields in project/trend.py:15, and what should happen if they are missing or null?

**請給例子**：Sample payload showing how missing or null fields are represented in the real stream.

**影響**：A KeyError or TypeError will occur if the field is missing or None.

- **verify_type**: inspect_sample
- **verify_step**: Examine raw message payloads from the production broker to confirm if fields can ever be absent or null.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-02 · format · project/trend.py:15

**我的假設**：The code assumes the 'ts' field is always a string matching the format '%Y-%m-%d %H:%M:%S'.

**問題**：Is the timestamp format strictly '%Y-%m-%d %H:%M:%S' in project/trend.py:15, or can it use ISO-8601 or other timezones?

**請給例子**：Sample timestamp strings from the production environment.

**影響**：ValueError will be raised by datetime.strptime if the format differs.

- **verify_type**: inspect_sample
- **verify_step**: Check production data documentation or sample logs for timestamp formatting.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-03 · ordering · project/trend.py:21

**我的假設**：The code assumes that records arrive sequentially in strictly increasing chronological order with distinct timestamps.

**問題**：Can records arrive out of order, duplicated, or with identical timestamps in project/trend.py:21?

**請給例子**：Sample sequence of records showing if out-of-order or duplicate timestamps occur.

**影響**：If records arrive out of order or with identical timestamps, minutes can be zero causing a ZeroDivisionError, or negative affecting the trend calculation.

- **verify_type**: ask_owner
- **verify_step**: Ask the data producer owner if event reordering or duplicate timestamps are possible in the live stream.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-04 · timing_batching · project/simulator.py:10

**我的假設**：The code assumes records are delivered one by one sequentially.

**問題**：Does the real environment deliver records individually or in batches in project/simulator.py:10?

**請給例子**：The exact delivery contract or client library function signature used for ingestion.

**影響**：If the real consumer receives batches instead of single records, the processing loop will iterate over JSON arrays incorrectly or fail to parse batch structures.

- **verify_type**: ask_owner
- **verify_step**: Confirm with the integration engineer whether the ingestion interface delivers single records or batched arrays.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

## 附錄：名詞與規範

### 狀態

- `uncertain`：還沒驗證。
- `verified`：在真實環境確認過，假設成立，並附上別人能重現的證據（見證據規範）。只能由人標記。
- `mismatch`：確認過，真實環境和假設不一樣，並附上證據。

狀態請用 `python -m handoff mark` 修改，不要直接改 status 那一行。

### 類別

- `format`：欄位名稱、型別、時間格式
- `null`：值可能缺少或是 null
- `units_sign`：單位（例如 °C 或 °F）、正負號
- `timing_batching`：資料一次來一筆，還是一次來一批
- `ordering`：資料順序錯亂或重複
- `volume`：一次來多少筆、分頁上限
- `errors`：失敗、逾時、流量限制

### 證據規範

每條證據都要寫「來源＋具體結果」（數字、格式或例子），而且要能回答該項目的問題。「沒問題」「確認過」「OK」這類話不算證據。

| 驗證方式 | 來源要寫 | 結果要寫 |
|---|---|---|
| `ask_owner` | 誰回答（角色或團隊）、什麼時候、在哪裡 | 對方的回答，盡量照原話 |
| `inspect_sample` | 樣本從哪裡撈、存在哪裡（只存去識別化的片段） | 看到什麼，要帶數字 |
| `run_check` | 跑了什麼指令、哪個版本 | 輸出結果 |

標成 `verified` 時，`ask_owner` 的證據一定要附連結（Discord 訊息、issue 等），讓別人能自己去看；截圖只能當 `uncertain` 或 `mismatch` 的參考，不能用來標 `verified`。

### 手動新增項目

複製上面任一項，貼到「## 項目」最後面再改。編號用 `H-01`、`H-02`……，`added_by` 寫 `human`，`status` 寫 `uncertain`，每個欄位都寫在同一行。空白範本在 handoff 工具的 README。
