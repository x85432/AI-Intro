# HANDOFF.md

> **AI 草擬，可能不完整。** 以下項目由 AI 根據程式碼列出，可能漏掉，也可能有錯。
> 作者請審過一遍，刪掉不對的、補上漏掉的；接收者請逐項驗證。名詞定義和證據規範在文末附錄。

- 掃描範圍：tests/real_issue_cases/r04_pge_billing/billing_api.py
- 狀態：uncertain 2｜verified 0｜mismatch 0

## 涵蓋表

怎麼看這張表：每一列是資料進入程式的一個位置，每一欄是一類可能出錯的假設（類別說明見附錄）。

- `A-01`：找到一個假設，詳細內容在下方同編號的項目
- `沒有處理（A-03）`：程式完全沒處理這類情況，詳細內容在該項目
- `檢查過，沒發現`：AI 檢查過這一格，沒找到假設，但不代表一定沒有
- `未檢查`：這一格沒被檢查過，是涵蓋的缺口，請自己看一下

| 資料邊界 | format | null | units_sign | timing_batching | ordering | volume | errors |
|---|---|---|---|---|---|---|---|
| tests/real_issue_cases/r04_pge_billing/billing_api.py:306 | A-01 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 |
| tests/real_issue_cases/r04_pge_billing/billing_api.py:518 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | A-02 |

## 項目

### A-01 · format · tests/real_issue_cases/r04_pge_billing/billing_api.py:306

**我的假設**：The code assumes dates will match one of the predefined ISO and portal date formats in _ISO_DATE_FORMATS.

**問題**：tests/real_issue_cases/r04_pge_billing/billing_api.py:306 assumes dates will match one of the predefined ISO and portal date formats in _ISO_DATE_FORMATS. Is the real environment like this and, if not, what are the exact date formats?

**請給例子**：Examples of any date strings returned by the real PGE API that do not match the listed formats.

**影響**：Unrecognized date formats will fail to parse and return None, causing missing or incorrect date fields in bill details and history.

- **verify_type**: inspect_sample
- **verify_step**: Inspect real API payload samples to verify if any unexpected date formats are returned.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-02 · errors · tests/real_issue_cases/r04_pge_billing/billing_api.py:518

**我的假設**：The code assumes that connection attempts can be retried up to MAX_AUTH_ATTEMPTS with exponential backoff.

**問題**：tests/real_issue_cases/r04_pge_billing/billing_api.py:518 assumes that connection attempts can be retried up to MAX_AUTH_ATTEMPTS with exponential backoff. Is the real environment like this and, if not, what are the exact retry counts and backoff intervals?

**請給例子**：Specification or observation of expected retry limits and backoff timing for API connection failures.

**影響**：Inappropriate retry limits or backoff intervals could lead to premature failure or getting blocked by rate limiters.

- **verify_type**: ask_owner
- **verify_step**: Ask the API integration owner about the rate limits and connection failure retry policies.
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
