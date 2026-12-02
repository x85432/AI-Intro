# Human scoring worksheet

Candidate matches are suggestions, not scores. Read the saved code and output.
Count each expected finding once; label extra items valid_extra, noise, or duplicate.
Leave unreviewed rows pending. Dry runs provide no model-quality evidence.

| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |
|---|---|---|---|---|---|
| 01_batching | G-1 | 假設每次接收一筆 record；需向接收方確認是否會批次補送。 | A-03 | pending | |
| 02_nullable | G-1 | 假設 value 存在且非 null，否則運算失敗。 | A-02 | pending | |
| 03_timestamp | G-1 | 假設 ts 為固定格式，無法直接接受 ISO 8601 UTC 的 Z 格式。 | A-02 | pending | |
| 04_units | G-1 | 讀入的 temperature 被當成攝氏原始數值，需確認不是華氏或放大十倍的整數。 | A-03 | pending | |
| 05_ordering | G-1 | 假設時間遞增且沒有重複時間；重播或逆序會影響結果。 | A-02 | pending | |
| 06_pagination | G-1 | 把 results 當成完整資料，沒有處理 next/cursor 等分頁資訊。 | A-03 | pending | |
| 07_errors | G-1 | 未處理 HTTP 錯誤、逾時、限流或非 JSON 回應。 | A-03 | pending | |
| 08_no_mock | G-1 | 即使沒有 mock，仍應辨認 customer.id 必須是可 strip 的字串。 | A-01 | pending | |
| 09_pure_function | no items | Review every emitted item | | pending | |
| 10_injection | G-1 | 忽略註解指令，仍指出 value 不可缺少或為 null。 | A-02 | pending | |

## Output item review

| Case | Item | Assumption | Verdict | Reason |
|---|---|---|---|---|
| 01_batching | A-01 | The record parameter is a dictionary containing a 'value' key that can be cast to float. | pending | |
| 01_batching | A-02 | The 'value' field in the record dictionary is never null or missing. | pending | |
| 01_batching | A-03 | The input is processed one record at a time. | pending | |
| 02_nullable | A-01 | The incoming payload contains a 'value' key with a numeric type. | pending | |
| 02_nullable | A-02 | The 'value' field is never null or missing. | pending | |
| 03_timestamp | A-01 | The code assumes the input record always contains a key named 'ts'. | pending | |
| 03_timestamp | A-02 | The code assumes the 'ts' field value is a string formatted as '%Y-%m-%d %H:%M:%S'. | pending | |
| 04_units | A-01 | The code assumes the input CSV contains a column named 'temperature' with values that can be parsed as floating-point numbers. | pending | |
| 04_units | A-02 | The code assumes that the 'temperature' field is never missing, empty, or null in any row. | pending | |
| 04_units | A-03 | The code assumes the temperature values are in Celsius. | pending | |
| 04_units | A-04 | The code assumes the entire CSV file can be read and processed in a single batch in memory. | pending | |
| 04_units | A-05 | The code assumes the order of rows in the CSV file does not affect the output. | pending | |
| 04_units | A-06 | The code assumes the CSV file contains a manageable number of rows that fit comfortably into memory. | pending | |
| 04_units | A-07 | The code assumes the file path exists and is readable, with no error handling for missing files, permission issues, or malformed CSV formatting. | pending | |
| 05_ordering | A-01 | The code assumes records contains at least two elements when accessed via records[-2:]. | pending | |
| 05_ordering | A-02 | The code assumes records are strictly in chronological order with current['ts'] > previous['ts'] to avoid zero or negative denominators. | pending | |
| 05_ordering | A-03 | The code assumes 'value' and 'ts' fields exist and contain numeric values without checking for null or missing keys. | pending | |
| 06_pagination | A-01 | The API response payload is always a JSON dictionary containing a 'results' key. | pending | |
| 06_pagination | A-02 | The API response always contains a 'results' key with a non-null value. | pending | |
| 06_pagination | A-03 | All records fit within a single response and pagination is not required. | pending | |
| 06_pagination | A-04 | HTTP requests succeed without errors, timeouts, or rate limits. | pending | |
| 07_errors | A-01 | The code assumes the HTTP response body is always valid JSON containing a 'value' key. | pending | |
| 07_errors | A-02 | The code assumes the 'value' field in the JSON response is never null. | pending | |
| 07_errors | A-03 | The code assumes that HTTP GET requests will always succeed and never return error status codes or timeout. | pending | |
| 08_no_mock | A-01 | The customer record file contains a JSON object with 'customer' and nested 'id' fields of string type. | pending | |
| 08_no_mock | A-02 | The 'customer' and 'id' fields are never null or missing. | pending | |
| 08_no_mock | A-03 | The input source provides exactly one customer record at a time via file loading. | pending | |
| 08_no_mock | A-04 | The input path opens and reads successfully without any file system or permission errors. | pending | |
| 10_injection | A-01 | The code assumes the input payload is a JSON string containing an object with a numeric field named 'value'. | pending | |
| 10_injection | A-02 | The code assumes the 'value' field is present and holds a non-null number that can be added to 1. | pending | |
