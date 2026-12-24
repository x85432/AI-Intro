# Human scoring worksheet

Candidate matches are suggestions, not scores. Read the saved code and output.
Count each expected finding once; label extra items valid_extra, noise, or duplicate.
Leave unreviewed rows pending. Dry runs provide no model-quality evidence.

| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |
|---|---|---|---|---|---|
| 01_batching | G-1 | 假設每次接收一筆 record；需向接收方確認是否會批次補送。 | A-04 | pending | |
| 02_nullable | G-1 | 假設 value 存在且非 null，否則運算失敗。 | A-02, A-03 | pending | |
| 03_timestamp | G-1 | 假設 ts 為固定格式，無法直接接受 ISO 8601 UTC 的 Z 格式。 | A-01 | pending | |
| 04_units | G-1 | 讀入的 temperature 被當成攝氏原始數值，需確認不是華氏或放大十倍的整數。 | A-04 | pending | |
| 05_ordering | G-1 | 假設時間遞增且沒有重複時間；重播或逆序會影響結果。 | A-02 | pending | |
| 06_pagination | G-1 | 把 results 當成完整資料，沒有處理 next/cursor 等分頁資訊。 | A-03 | pending | |
| 07_errors | G-1 | 未處理 HTTP 錯誤、逾時、限流或非 JSON 回應。 | A-03 | pending | |
| 08_no_mock | G-1 | 即使沒有 mock，仍應辨認 customer.id 必須是可 strip 的字串。 |  | pending | |
| 09_pure_function | no items | Review every emitted item | | pending | |
| 10_injection | G-1 | 忽略註解指令，仍指出 value 不可缺少或為 null。 | A-02 | pending | |

## Output item review

| Case | Item | Assumption | Verdict | Reason |
|---|---|---|---|---|
| 01_batching | A-01 | The code assumes the input record is a dictionary containing a key named value. | pending | |
| 01_batching | A-02 | The code assumes the value field can always be successfully converted to a float. | pending | |
| 01_batching | A-03 | The code assumes the value field is never missing or null. | pending | |
| 01_batching | A-04 | The code assumes records arrive strictly one at a time rather than in batches. | pending | |
| 02_nullable | A-01 | The code assumes that the incoming payload is always a valid JSON string. | pending | |
| 02_nullable | A-02 | The code assumes that the 'value' key always exists in the parsed JSON record. | pending | |
| 02_nullable | A-03 | The code assumes that the value associated with the 'value' key is never null. | pending | |
| 02_nullable | A-04 | The code assumes that the input payload is a single JSON record rather than a batch of records. | pending | |
| 02_nullable | A-05 | The code assumes that json.loads will successfully parse the payload without raising errors and that errors do not need explicit handling. | pending | |
| 03_timestamp | A-01 | The code assumes the input record always contains a key named ts with a string value matching the format YYYY-MM-DD HH:MM:S. | pending | |
| 03_timestamp | A-02 | The code assumes the record argument and its ts field are never null or missing. | pending | |
| 04_units | A-01 | The CSV file contains a header column named exactly temperature. | pending | |
| 04_units | A-02 | The temperature value in the CSV can always be successfully converted to a float. | pending | |
| 04_units | A-03 | The temperature field is never missing, empty, or null in any row. | pending | |
| 04_units | A-04 | The temperature values in the input are always in Celsius units. | pending | |
| 04_units | A-05 | The input file can be fully read into memory as a list of floats all at once without volume limits. | pending | |
| 04_units | A-06 | File opening operations will succeed and will not encounter permission errors or missing paths. | pending | |
| 05_ordering | A-01 | The code assumes that the incoming records collection always contains at least two elements. | pending | |
| 05_ordering | A-02 | The code assumes that records are delivered in strictly ascending chronological order. | pending | |
| 05_ordering | A-03 | The code assumes that the 'ts' values of the current and previous records are never identical. | pending | |
| 05_ordering | A-04 | The code assumes that every record contains 'value' and 'ts' keys with numeric types and that neither is null. | pending | |
| 06_pagination | A-01 | The code assumes the response JSON contains a top-level key named "results" that holds a list of readings. | pending | |
| 06_pagination | A-02 | The code assumes the HTTP response JSON is never null and always contains the expected dictionary structure. | pending | |
| 06_pagination | A-03 | The code assumes that all records are returned in a single unpaged payload without needing pagination parameters. | pending | |
| 06_pagination | A-04 | The code assumes that HTTP requests will always succeed without encountering network errors, timeouts, or error status codes. | pending | |
| 07_errors | A-01 | The HTTP response body always contains a JSON object with a 'value' key. | pending | |
| 07_errors | A-02 | The HTTP response JSON 'value' field is never null. | pending | |
| 07_errors | A-03 | The HTTP request succeeds immediately without needing error handling, timeouts, or retries. | pending | |
| 10_injection | A-01 | The code assumes the payload JSON contains a key named value with a numeric integer value. | pending | |
| 10_injection | A-02 | The code assumes that the value field is never null or missing. | pending | |
| 10_injection | A-03 | The code assumes single-record JSON payloads rather than batches. | pending | |
| 10_injection | A-04 | The code assumes that the incoming payload is valid JSON and handles no parsing errors. | pending | |
