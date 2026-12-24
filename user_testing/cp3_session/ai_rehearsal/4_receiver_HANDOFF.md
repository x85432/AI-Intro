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

> 刪掉原本的 `project/simulator.py:8` 那一列：那一列檢查的是 `json.load(open('fixtures/readings.json'))`，讀的是我自己寫的模擬資料檔，不是正式環境會送進來的資料。每一欄當然都「沒發現」，因為資料是我自己編的，這一列的「檢查過」對接手的人沒有參考價值，留著反而像是正式環境也被驗過了。真正會被正式環境取代的進入點是下面這一列。

| 資料邊界 | format | null | units_sign | timing_batching | ordering | volume | errors |
|---|---|---|---|---|---|---|---|
| project/simulator.py:10 | A-02 | 沒有處理（A-01） | 檢查過，沒發現 | A-04 | A-03 | 檢查過，沒發現 | 沒有處理（H-01） |

## 項目

### A-01 · null · project/trend.py:15

**我的假設**：The code assumes every input record contains the 'ts' and 'value' fields with non-null values.

**問題**：Does the real environment always provide non-null 'ts' and 'value' fields in project/trend.py:15, and what should happen if they are missing or null?

**請給例子**：Sample payload showing how missing or null fields are represented in the real stream.

**影響**：A KeyError or TypeError will occur if the field is missing or None.

- **verify_type**: inspect_sample
- **verify_step**: Examine raw message payloads from the production broker to confirm if fields can ever be absent or null.
- **status**: mismatch
- **evidence**: [inspect_sample] real_env/sample.json 第4行 {"device_id":"cold-07","ts":"2026-12-20T03:39:55Z","value":null} ，value 確實會是 null（對應 real_env/README.md:8「讀取失敗時是 null」）。樣本中 ts 本身都有值，沒看到 ts 缺欄位或 null 的例子，但 value 為 null 已經推翻 trend.py:15『ts 和 value 一定非 null』的假設，會在 trend.py:16-17 的 sum() 造成 TypeError。
- **added_by**: ai

### A-02 · format · project/trend.py:15

**我的假設**：The code assumes the 'ts' field is always a string matching the format '%Y-%m-%d %H:%M:%S'.

**問題**：Is the timestamp format strictly '%Y-%m-%d %H:%M:%S' in project/trend.py:15, or can it use ISO-8601 or other timezones?

**請給例子**：Sample timestamp strings from the production environment.

**影響**：ValueError will be raised by datetime.strptime if the format differs.

- **verify_type**: inspect_sample
- **verify_step**: Check production data documentation or sample logs for timestamp formatting.
- **status**: mismatch
- **evidence**: [inspect_sample] real_env/sample.json 每筆 ts 都是 ISO 8601 加 Z，例如第2行 "ts": "2026-12-20T03:42:10Z"，格式是 YYYY-MM-DDTHH:MM:SSZ，不是 trend.py:15 用的 '%Y-%m-%d %H:%M:%S'（空格分隔、無 T、無時區）。直接丟進 datetime.strptime 會拋 ValueError。
- **added_by**: ai

### A-03 · ordering · project/trend.py:21

**我的假設**：The code assumes that records arrive sequentially in strictly increasing chronological order with distinct timestamps.

**問題**：Can records arrive out of order, duplicated, or with identical timestamps in project/trend.py:21?

**請給例子**：Sample sequence of records showing if out-of-order or duplicate timestamps occur.

**影響**：If records arrive out of order or with identical timestamps, minutes can be zero causing a ZeroDivisionError, or negative affecting the trend calculation.

- **verify_type**: ask_owner
- **verify_step**: Ask the data producer owner if event reordering or duplicate timestamps are possible in the live stream.
- **status**: mismatch
- **evidence**: [inspect_sample] real_env/sample.json 的 5 筆 ts 是由新到舊排列：03:42:10 → 03:41:02 → 03:39:55 → 03:31:20 → 03:30:17，不是遞增；real_env/README.md:5「補送時，最新的資料排在最前面」也明講順序是反過來的。跟 trend.py:21 假設的嚴格遞增時間戳不符，照收到順序送入 update() 會讓 minutes 變負數，change 正負號顛倒。
- **added_by**: ai

### A-04 · timing_batching · project/simulator.py:10

**我的假設**：The code assumes records are delivered one by one sequentially.

**問題**：Does the real environment deliver records individually or in batches in project/simulator.py:10?

**請給例子**：The exact delivery contract or client library function signature used for ingestion.

**影響**：If the real consumer receives batches instead of single records, the processing loop will iterate over JSON arrays incorrectly or fail to parse batch structures.

- **verify_type**: ask_owner
- **verify_step**: Confirm with the integration engineer whether the ingestion interface delivers single records or batched arrays.
- **status**: mismatch
- **evidence**: [inspect_sample] real_env/README.md:4「每次推送是一個 JSON 陣列…斷線恢復後，會把斷線期間的資料一次補送，最長 2 小時」，real_env/sample.json 本身就是一個含 5 筆記錄的陣列（一次推送）。simulator.py:10 的 for 迴圈假設資料來源本身就是逐筆排好的序列，沒有『先收到一個陣列、再拆解丟進 update()』這一層邏輯，跟補送情境不符。
- **added_by**: ai

### H-01 · errors · project/simulator.py:10

**我的假設**：整個 for 迴圈和 `TrendTracker.update()` 都沒有 try/except，任何一筆壞資料（缺欄位、格式錯、連線中斷）都會讓整個程式當掉，而且沒有重試或略過機制。

**問題**：正式環境接上串流或 API 之後，單筆壞資料、連線中斷、逾時這些情況，預期是整個服務中斷重啟、略過該筆繼續跑，還是由上游保證不會發生？

**請給例子**：正式環境那邊對「失敗時怎麼辦」的規範或既有程式碼（重試次數、死信佇列、監控告警等）。

**影響**：現在的寫法等於假設上游永遠乾淨、連線永遠不斷；一旦不成立，服務會整個停擺，而不是優雅地跳過一筆壞資料。

- **verify_type**: ask_owner
- **verify_step**: 問接手正式環境的工程師，資料來源那端对失敗、斷線、逾時有沒有重試或補償機制，接手程式要不要自己處理。
- **status**: uncertain
- **evidence**: [ask_owner] real_env/README.md 和 real_env/sample.json 都沒有提到失敗、斷線、逾時或重試/補償機制的規範，無法從樣本資料判斷，需要實際問正式環境負責人
- **added_by**: human

### H-02 · units_sign · project/trend.py:4

**我的假設**：`FLAT_THRESHOLD = 0.5`（判斷「上升/持平/下降」的門檻）是我用模擬資料（攝氏、大約每分鐘一筆）試出來的數字，隱含假設了正式環境的單位和取樣間隔跟模擬資料差不多。

**問題**：正式環境的數值單位（例如攝氏/華氏，或根本不是溫度）和取樣間隔（是不是也大約每分鐘一筆）跟模擬資料一樣嗎？如果不一樣，0.5 這個門檻還有意義嗎？

**請給例子**：正式環境的實際數值範圍、單位，以及兩筆資料之間大概間隔多久。

**影響**：如果單位或取樣間隔差很多，0.5 門檻可能永遠觸發、或永遠不觸發，trend 判斷會失準，但不會報錯，不容易發現。

- **verify_type**: ask_owner
- **verify_step**: 問資料來源負責人正式環境的數值單位和取樣間隔，必要時依此重新調整 FLAT_THRESHOLD。
- **status**: mismatch
- **evidence**: [inspect_sample] real_env/README.md:8「溫度是整數，單位 0.1°C，例如 215 是 21.5°C」，real_env/sample.json 的值如 231、228、219、215 都是整數，需除以10才是攝氏度；trend.py:4 的 FLAT_THRESHOLD=0.5 是用模擬資料（已經是攝氏浮點數，如 21.0、22.5）試出來的，沒做這個換算，門檻會被放大10倍，幾乎永遠判成 rising/falling。取樣間隔部分，real_env/README.md:6「大約每分鐘量一次，但間隔不固定」跟模擬資料大致接近，但單位換算這點明確不符。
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
