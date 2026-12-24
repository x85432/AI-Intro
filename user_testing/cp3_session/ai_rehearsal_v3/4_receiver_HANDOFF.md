# HANDOFF.md

> **AI 草擬，可能不完整。** 以下項目由 AI 根據程式碼列出，可能漏掉，也可能有錯。
> 作者請審過一遍，刪掉不對的、補上漏掉的；接收者請逐項驗證。名詞定義和證據規範在文末附錄。

- 掃描範圍：project/simulator.py、project/trend.py
- 狀態：uncertain 1｜verified 0｜mismatch 5

## 涵蓋表

怎麼看這張表：每一列是資料進入程式的一個位置，每一欄是一類可能出錯的假設（類別說明見附錄）。

- `A-01`：找到一個假設，詳細內容在下方同編號的項目
- `沒有處理（A-03）`：程式完全沒處理這類情況，詳細內容在該項目
- `檢查過，沒發現`：AI 檢查過這一格，沒找到假設，但不代表一定沒有
- `未檢查`：這一格沒被檢查過，是涵蓋的缺口，請自己看一下

| 資料邊界 | format | null | units_sign | timing_batching | ordering | volume | errors |
|---|---|---|---|---|---|---|---|
| project/simulator.py:8 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 |
| project/simulator.py:10 | A-02 | 沒有處理（A-01） | 檢查過，沒發現 | 檢查過，沒發現 | 沒有處理（A-03） | 檢查過，沒發現 | 檢查過，沒發現 |

## 項目

### A-01 · null · project/simulator.py:11

**我的假設**：The code assumes every incoming record contains 'ts' and 'value' fields.

**問題**：Does the real data source guarantee that 'ts' and 'value' are never missing or null (project/simulator.py:11)? If not, what fallback should be used?

**請給例子**：Sample payload showing optional or nullable fields.

**影響**：A KeyError or TypeError will be raised when accessing missing keys.

- **verify_type**: inspect_sample
- **verify_step**: Inspect the raw schema or sample JSON from the production API to verify whether fields can be null or omitted.
- **status**: mismatch
- **evidence**: [ask_owner] 正式環境負責人，2026-12-24，交接測試對話中由主持人轉述（無連結）。回答：「讀取失敗時，value 會是 null。ts 會不會缺，我不清楚。」本機用假資料呼叫 TrendTracker.update：value=None 丟 TypeError，且 None 留在窗口內，之後正常的資料也持續出錯。ts 是否會缺仍未知。
- **added_by**: ai

### A-02 · format · project/trend.py:15

**我的假設**：The code assumes timestamp strings strictly match the format '%Y-%m-%d %H:%M:%S'.

**問題**：Are timestamps in the real environment always formatted as '%Y-%m-%d %H:%M:%S' (project/trend.py:15)? If not, what exact format or timezone offset is used?

**請給例子**：Sample timestamp strings from the production environment.

**影響**：ValueError will be raised during datetime parsing if the format differs.

- **verify_type**: inspect_sample
- **verify_step**: Check production sample data to confirm the exact datetime string representation.
- **status**: mismatch
- **evidence**: [ask_owner] 正式環境負責人，2026-12-24，交接測試對話中由主持人轉述（無連結）。照抄的實際值：2026-12-20T03:42:10Z（UTC，ISO 8601）。本機用此字串呼叫 update 丟 ValueError（不符 %Y-%m-%d %H:%M:%S）。
- **added_by**: ai

### A-03 · ordering · project/trend.py:21

**我的假設**：The code assumes consecutive records have strictly increasing timestamps so that minutes difference is positive.

**問題**：Can real records arrive out of order, duplicated, or with identical timestamps (project/trend.py:21)? If so, what is the expected handling?

**請給例子**：A sequence of records demonstrating potential out-of-order or duplicate timestamps.

**影響**：ZeroDivisionError will occur if minutes is zero, or incorrect trend direction if records are out of order.

- **verify_type**: ask_owner
- **verify_step**: Ask the data producer engineer whether consumer streams guarantee strictly increasing timestamps without duplicates.
- **status**: mismatch
- **evidence**: [ask_owner] 正式環境負責人，2026-12-24，交接測試對話中由主持人轉述（無連結）。回答：「（順序）不一定。斷線後補送的那批，最新的排在最前面。」是否重複送達、同時間兩筆如何處理：「我不清楚」。本機實測：兩筆同時間丟 ZeroDivisionError；實際一路上升的資料以新到舊補送時，程式判為 falling。
- **added_by**: ai

### H-01 · units_sign · project/trend.py:6

**我的假設**：程式假設 value 的單位是 °C，升降門檻 0.5 是每分鐘 °C。

**問題**：正式資料的溫度單位是什麼？

**請給例子**：一個實際的 value 值和它代表的溫度。

**影響**：數值被放大 10 倍，實際每分鐘 0.05°C 以上的變化就會被判成 rising 或 falling。

- **verify_type**: ask_owner
- **verify_step**: 詢問負責人單位，並用樣本確認。
- **status**: mismatch
- **evidence**: [ask_owner] 正式環境負責人，2026-12-24，交接測試對話中由主持人轉述（無連結）。回答：「單位是 0.1°C，215 是 21.5°C。」本機實測 215→217（每分鐘實際升 0.2°C）判為 rising，換成 21.5→21.7 判為 flat。
- **added_by**: human

### H-02 · timing_batching · project/trend.py:9

**我的假設**：程式假設資料一次一筆、間隔穩定，「最近 5 筆」代表最近幾分鐘。

**問題**：斷線時資料怎麼送？間隔固定嗎？

**請給例子**：斷線恢復後送來的一個完整訊息。

**影響**：一批最長 2 小時的資料目前沒有地方拆開處理；窗口可能跨過空檔，把新舊資料平均在一起。

- **verify_type**: inspect_sample
- **verify_step**: 取得一個斷線恢復後的訊息樣本，確認結構與筆數。
- **status**: mismatch
- **evidence**: [ask_owner] 正式環境負責人，2026-12-24，交接測試對話中由主持人轉述（無連結）。回答：「大約一分鐘一筆，但不固定，斷線時會有空檔。」「斷線恢復後會把累積的一次送過來，最長 2 小時的量。」訊息的實際結構沒看到樣本。
- **added_by**: human

### H-03 · ordering · project/trend.py:13

**我的假設**：程式假設所有資料來自同一個感測器。

**問題**：同一個資料流會不會混有多個 device_id？共有幾個？

**請給例子**：含不同 device_id 的一段連續訊息。

**影響**：不同感測器的值混進同一個窗口，趨勢判斷沒有意義。

- **verify_type**: inspect_sample
- **verify_step**: 撈一段正式資料，統計不同的 device_id 數量。
- **status**: uncertain
- **evidence**: [ask_owner] 正式環境負責人，2026-12-24，交接測試對話中由主持人轉述（無連結）。回答：「每筆有 device_id。會不會混在一起，我不清楚。」送到本程式的 device_id 數量：「我不清楚。」
- **added_by**: human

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
