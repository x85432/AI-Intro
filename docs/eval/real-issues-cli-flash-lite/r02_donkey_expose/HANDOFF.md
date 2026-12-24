# HANDOFF.md

> **AI 草擬，可能不完整。** 以下項目由 AI 根據程式碼列出，可能漏掉，也可能有錯。
> 作者請審過一遍，刪掉不對的、補上漏掉的；接收者請逐項驗證。名詞定義和證據規範在文末附錄。

- 掃描範圍：tests/real_issue_cases/r02_donkey_expose/registry/expose.py
- 狀態：uncertain 2｜verified 0｜mismatch 0

## 涵蓋表

怎麼看這張表：每一列是資料進入程式的一個位置，每一欄是一類可能出錯的假設（類別說明見附錄）。

- `A-01`：找到一個假設，詳細內容在下方同編號的項目
- `沒有處理（A-03）`：程式完全沒處理這類情況，詳細內容在該項目
- `檢查過，沒發現`：AI 檢查過這一格，沒找到假設，但不代表一定沒有
- `未檢查`：這一格沒被檢查過，是涵蓋的缺口，請自己看一下

| 資料邊界 | format | null | units_sign | timing_batching | ordering | volume | errors |
|---|---|---|---|---|---|---|---|
| tests/real_issue_cases/r02_donkey_expose/registry/expose.py:51 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 |
| tests/real_issue_cases/r02_donkey_expose/registry/expose.py:600 | 檢查過，沒發現 | A-01 | 檢查過，沒發現 | A-02 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 |

## 項目

### A-01 · null · tests/real_issue_cases/r02_donkey_expose/registry/expose.py:606

**我的假設**：The response from deployment status polling endpoint always contains a status string field.

**問題**：Does the real environment always return a 'status' field in the deployment status response (tests/real_issue_cases/r02_donkey_expose/registry/expose.py:606), and if it can be missing or null, what status should be assumed?

**請給例子**：An API sample of the deployment status JSON response when the field is missing or null.

**影響**：If the status field is missing, status will be None, causing the deployment loop to either hang indefinitely or fail incorrectly.

- **verify_type**: inspect_sample
- **verify_step**: Examine the API sample from the control plane to check if the status field can be absent.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-02 · timing_batching · tests/real_issue_cases/r02_donkey_expose/registry/expose.py:618

**我的假設**：Polling deployment status waits 5.0 seconds between each request and times out after 180.0 seconds.

**問題**：Are the polling interval (_POLL_S = 5.0) and timeout (_DEPLOY_TIMEOUT_S = 180.0) at tests/real_issue_cases/r02_donkey_expose/registry/expose.py:618 sufficient for the real gateway deployment speed?

**請給例子**：The maximum observed deployment application time for heavy or large assets in the production environment.

**影響**：If deployments take longer than 180 seconds in the real environment, valid deployments will prematurely fail with a timeout.

- **verify_type**: ask_owner
- **verify_step**: Ask the platform engineer what the typical and maximum deployment application duration is on the real gateway.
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
