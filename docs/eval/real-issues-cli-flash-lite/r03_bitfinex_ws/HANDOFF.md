# HANDOFF.md

> **AI 草擬，可能不完整。** 以下項目由 AI 根據程式碼列出，可能漏掉，也可能有錯。
> 作者請審過一遍，刪掉不對的、補上漏掉的；接收者請逐項驗證。名詞定義和證據規範在文末附錄。

- 掃描範圍：tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py
- 狀態：uncertain 7｜verified 0｜mismatch 0

## 涵蓋表

怎麼看這張表：每一列是資料進入程式的一個位置，每一欄是一類可能出錯的假設（類別說明見附錄）。

- `A-01`：找到一個假設，詳細內容在下方同編號的項目
- `沒有處理（A-03）`：程式完全沒處理這類情況，詳細內容在該項目
- `檢查過，沒發現`：AI 檢查過這一格，沒找到假設，但不代表一定沒有
- `未檢查`：這一格沒被檢查過，是涵蓋的缺口，請自己看一下

| 資料邊界 | format | null | units_sign | timing_batching | ordering | volume | errors |
|---|---|---|---|---|---|---|---|
| tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60 | A-01 | 檢查過，沒發現 | 檢查過，沒發現 | A-04 | A-05 | A-06 | 未檢查 |
| tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:61 | A-01 | A-02 | A-03 | 檢查過，沒發現 | 檢查過，沒發現 | 檢查過，沒發現 | A-07 |

## 項目

### A-01 · format · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:61

**我的假設**：The code assumes incoming WebSocket messages are JSON-encoded strings containing either a dictionary or a list.

**問題**：Does the Bitfinex WebSocket send JSON-encoded strings, and are they always either dictionaries or lists (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:61)? If not, what exact format or types can be received?

**請給例子**：Sample raw messages from the real Bitfinex WebSocket server.

**影響**：json.loads will raise an exception or non-dict/non-list data will be ignored or cause type errors.

- **verify_type**: inspect_sample
- **verify_step**: Capture raw websocket messages during a live session and inspect their types and structure.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-02 · null · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:65

**我的假設**：The code assumes that subscription response events contain 'chanId' as an integer and 'symbol' as a string.

**問題**：Can 'chanId' or 'symbol' be null, missing, or of a different type in subscription responses (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:65)? If so, what are their possible alternative types or values?

**請給例子**：Sample subscription confirmation JSON objects from the API.

**影響**：Missing channels will not be added to the channel_map, causing subsequent ticker messages to be silently ignored.

- **verify_type**: inspect_sample
- **verify_step**: Log all subscription response payloads from the WebSocket connection.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-03 · units_sign · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:82

**我的假設**：The code assumes ticker payload data elements at index 6 represent the last price and can be directly converted to float.

**問題**：Are price values always positive numbers and denominated in standard units without multipliers (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:82)? If not, what sign or unit conventions apply?

**請給例子**：Sample ticker payload arrays showing price values and their precision.

**影響**：Prices could be incorrectly parsed, leading to invalid financial calculations downstream.

- **verify_type**: ask_owner
- **verify_step**: Ask the Bitfinex API documentation maintainers about the exact format and precision of ticker price fields.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-04 · timing_batching · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60

**我的假設**：The code assumes that messages arrive one by one sequentially and can be processed synchronously in an async loop.

**問題**：Can the WebSocket send multiple messages or frames in a single batch or burst (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60)? If so, what is the maximum burst frequency or batch structure?

**請給例子**：Message frequency and batching behavior logs under high market volatility.

**影響**：Single-message processing per recv call might lag behind high-frequency market updates during peak volume.

- **verify_type**: run_check
- **verify_step**: Measure message arrival intervals and throughput during high-traffic trading hours.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-05 · ordering · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60

**我的假設**：The code assumes subscription acknowledgments can arrive out of order relative to subsequent ticker messages for that channel.

**問題**：Can ticker messages arrive before the corresponding subscription acknowledgment event (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60)? If so, what happens to those early messages?

**請給例子**：Sequence logs of subscription responses versus initial ticker arrays.

**影響**：Ticker messages arriving before subscription mapping is stored will be dropped by the channel_map check.

- **verify_type**: run_check
- **verify_step**: Trace message order during connection startup to check if data frames arrive before the subscribed event.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-06 · volume · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60

**我的假設**：The code assumes incoming WebSocket message sizes and frame volumes do not exceed standard websocket buffer limits.

**問題**：What is the maximum size of a single message frame or the rate of incoming messages per second (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:60)?

**請給例子**：Network metrics showing peak message sizes and rates.

**影響**：Extremely large frames or high message volume could cause memory spikes or buffer overflows.

- **verify_type**: ask_owner
- **verify_step**: Consult Bitfinex API specifications regarding frame size limits.
- **status**: uncertain
- **evidence**:
- **added_by**: ai

### A-07 · errors · tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:94

**我的假設**：The code assumes connection drops, network timeouts, and protocol errors are transient and can be handled by a reconnect loop with exponential backoff.

**問題**：Are all connection failures and WebSocket exceptions recoverable via reconnection, or are there fatal error codes that require termination (tests/real_issue_cases/r03_bitfinex_ws/api/websocket/bitfinex.py:94)?

**請給例子**：List of WebSocket error codes and close codes sent by Bitfinex.

**影響**：Unrecoverable error codes could cause the client to loop endlessly trying to reconnect without success.

- **verify_type**: ask_owner
- **verify_step**: Check Bitfinex documentation for error codes that mandate client termination instead of reconnection.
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
