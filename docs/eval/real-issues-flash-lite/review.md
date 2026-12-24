# Human scoring worksheet

Candidate matches are suggestions, not scores. Read the saved code and output.
Count each expected finding once; label extra items valid_extra, noise, or duplicate.
Leave unreviewed rows pending. Dry runs provide no model-quality evidence.

| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |
|---|---|---|---|---|---|
| r01_opencti_cpe | G-1 | 用 resultsPerPage 當迴圈次數去讀 products[i]，假設 API 宣稱的筆數等於實際回傳的筆數；NVD 最後一頁實際少 5 筆，造成 IndexError。 | A-12 | miss | A-12 cites resultsPerPage but worries about too many items (memory); the issue is fewer products than announced. Scored by x85432. |
| r02_donkey_expose | G-1 | 假設一次 limit=500 的讀取就能拿到全部 instance，且 total 與 rows 是同一種單位；伺服器實際每次最多回 100 筆，而且 total 算的是 asset 不是 instance。 |  | hit | A-10: makes the reader doubt that the 500 limit really returns everything. A-04: its impact (instances cannot be counted accurately) leads to the total-unit mismatch. Scored by x85432. |
| r03_bitfinex_ws | G-1 | 假設每個交易對代號都只要在前面加 t（如 tAVAXUSD）；部分市場實際要用冒號格式（tAVAX:USD），否則訂閱被拒，且程式沒處理拒絕訊息，看起來像沒資料。 |  | miss | No item questions the t-prefix symbol format. Scored by x85432. |
| r04_pge_billing | G-1 | 直接取 premiseInfo[0].saDetails[0]，假設第一筆服務合約就是有效的那筆；實際上第一筆可能已停用（STOPPED），而且查詢沒要求 saStatus 欄位。 |  | miss | No item questions taking the first premise/agreement or its status. Scored by x85432. |
| r05_nest_milestone | G-1 | 值為 None 就跳過不更新，假設 None 代表「沒有資料」；GitHub 的 due_on=null 其實代表截止日已移除，導致舊日期留著。 | A-02 | miss | A-02 names the skip-None step, but its impact is invalid values being saved, not None meaning cleared and the old value being kept. First scored hit, changed to miss against the written criterion. Scored by x85432. |
| r06_memu_embedding | G-1 | 照 response.data 的陣列順序對應輸入文字，假設 API 依輸入順序回傳；應依每筆的 index 對應。 |  | hit (via G-2) | Same assumption as G-2; README counts either. Scored by x85432. |
| r06_memu_embedding | G-2 | 同一個假設的 httpx 版本：照 data 陣列順序取 embedding，忽略 index。 | A-05 | hit | A-05 states the API may not return vectors in input order, so vectors could be misaligned. Scored by x85432. |
| r07_coldguard_tz | G-1 | 用 dateutil 解析沒有時區的時間戳再取 timestamp()，假設資料的時區與執行程式的機器相同。 |  | miss | Reserve case. No item mentions timezone. Scored by x85432. |
| r07_coldguard_tz | G-2 | 同一個假設，出現在 dict 輸入的路徑。 |  | miss | Reserve case. Same as G-1. Scored by x85432. |

## Output item review

| Case | Item | Assumption | Verdict | Reason |
|---|---|---|---|---|
| r01_opencti_cpe | A-01 | The NIST API response headers contain a "message" header on error responses. | pending | |
| r01_opencti_cpe | A-02 | The NIST API returns a JSON payload containing resultsPerPage, startIndex, and totalResults keys. | pending | |
| r01_opencti_cpe | A-03 | CPE name strings follow the standard colon-separated CPE format with at least 9 components. | pending | |
| r01_opencti_cpe | A-04 | The NIST API response JSON contains products list with cpe objects containing cpeName, deprecated status, and titles. | pending | |
| r01_opencti_cpe | A-05 | Response fields such as resultsPerPage, startIndex, and totalResults can be missing or null in the API payload. | pending | |
| r01_opencti_cpe | A-06 | The "message" header or its value can be absent from error responses. | pending | |
| r01_opencti_cpe | A-07 | CPE language tags or title fields can be missing or set to wildcard values. | pending | |
| r01_opencti_cpe | A-08 | Timestamps and intervals are positive numbers representing UTC seconds. | pending | |
| r01_opencti_cpe | A-09 | Pagination is handled sequentially using startIndex increments based on resultsPerPage. | pending | |
| r01_opencti_cpe | A-10 | A 6-second delay between batch requests is sufficient to avoid rate limiting. | pending | |
| r01_opencti_cpe | A-11 | Records returned by the NIST API do not require re-ordering or duplicate removal during pagination. | pending | |
| r01_opencti_cpe | A-12 | The NIST API supports returning results in pages up to the advertised resultsPerPage limit. | pending | |
| r01_opencti_cpe | A-13 | Transient errors like 429, 500, 502, 503, and 504 can be successfully retried using the configured Retry strategy. | pending | |
| r02_donkey_expose | A-01 | The environment list API returns a JSON object containing a 'data' key with a list of environment dicts, where each dict has string 'name' and 'id' fields. | pending | |
| r02_donkey_expose | A-02 | The gateways listing API returns a JSON object containing a 'content' key with a list of gateway dicts, each having 'name' and 'id' fields. | pending | |
| r02_donkey_expose | A-03 | The gateway detail API response contains 'status' as a string, 'portConfiguration.ingress.port' as an integer, and 'configuration.ingress.publicUrl' as a string. | pending | |
| r02_donkey_expose | A-04 | The API Manager instances listing API returns a dictionary with 'assets' containing 'apis', and a 'total' integer field. | pending | |
| r02_donkey_expose | A-05 | The policies listing API returns a dictionary containing a 'policies' list, where each row has a 'template' object with 'groupId', 'assetId', and 'assetVersion' fields. | pending | |
| r02_donkey_expose | A-06 | The deployment status and detail APIs return objects containing 'deployment' with 'expectedStatus', 'targetId', 'targetName', 'id', and a 'status' field. | pending | |
| r02_donkey_expose | A-07 | All API responses read via self.read are valid JSON objects (dictionaries at the root level). | pending | |
| r02_donkey_expose | A-08 | Optional fields such as environment name/id, gateway port/publicUrl, instance endpoint URI, and deployment metadata can be safely accessed using .get() and default to null/None. | pending | |
| r02_donkey_expose | A-09 | Poll intervals and timeout limits are fixed at 5 seconds and 180 seconds respectively. | pending | |
| r02_donkey_expose | A-10 | Instance listing results fit within _LIST_LIMIT (500 records) and paging is not required for find_instance. | pending | |
| r03_bitfinex_ws | A-01 | WebSocket incoming message can be parsed as valid JSON. | pending | |
| r03_bitfinex_ws | A-02 | Subscription confirmation messages contain non-null chanId and symbol fields. | pending | |
| r03_bitfinex_ws | A-03 | Ticker messages arrive as a list where index 6 is the last price and can be cast to float. | pending | |
| r03_bitfinex_ws | A-04 | WebSocket messages are received sequentially as single JSON texts or arrays, one at a time. | pending | |
| r03_bitfinex_ws | A-05 | Ticker and subscription messages arrive in correct logical order where subscription responses precede data. | pending | |
| r03_bitfinex_ws | A-06 | Incoming websocket messages are of reasonable size and do not exceed memory limits. | pending | |
| r03_bitfinex_ws | A-07 | Network disconnections and socket errors are transient and can be handled via reconnect with exponential backoff. | pending | |
| r04_pge_billing | A-01 | The response contains an account detail list under the exact JSON key path getAccountDetailList.accounts. | pending | |
| r04_pge_billing | A-02 | The account list or account entry can be missing or null in the response. | pending | |
| r04_pge_billing | A-03 | The payment history records contain paymentHistoryDetails with expected fields and types. | pending | |
| r04_pge_billing | A-04 | Payment history details or totalDetailsRecords can be missing or null. | pending | |
| r04_pge_billing | A-05 | Energy tracker details fields exist and follow expected numeric formatting. | pending | |
| r04_pge_billing | A-06 | Energy tracker details or billing period fields can be null or absent. | pending | |
| r04_pge_billing | A-07 | Net metering details return a dictionary under getNetMeteringDetails. | pending | |
| r04_pge_billing | A-08 | Net metering response or its nested fields can be null. | pending | |
| r04_pge_billing | A-09 | Programs enrollment status details return energyShifting and renewables lists. | pending | |
| r04_pge_billing | A-10 | Program enrollment lists or individual fields can be null or missing. | pending | |
| r05_nest_milestone | A-01 | The code assumes that github.Milestone.Milestone objects provide attributes corresponding to the mapped fields such as body, closed_at, closed_issues_count, created_at, due_on, number, open_issues_count, state, title, updated_at, and url. | pending | |
| r05_nest_milestone | A-02 | The code assumes that attributes on the GitHub milestone object can be safely checked for None and skipped if missing, but otherwise converted directly. | pending | |
| r05_nest_milestone | A-03 | The code assumes that update_data processes a single gh_milestone record at a time and does not expect or handle a batch of milestones directly in this method. | pending | |
| r06_memu_embedding | A-01 | The API response dictionary contains a "data" key which is a list containing objects with an "embedding" key. | pending | |
| r06_memu_embedding | A-02 | The input data dictionary passed to parse_embedding_response can never be missing the "data" key or contain null values. | pending | |
| r06_memu_embedding | A-03 | The response data contains embedding vectors as lists of floats without any unexpected null elements. | pending | |
| r06_memu_embedding | A-04 | The API endpoint expects inputs in batches and the SDK handles chunking according to the specified batch size without rate-limit errors. | pending | |
| r06_memu_embedding | A-05 | The API returns embedding vectors in the exact same order as the input strings sent in the request. | pending | |
| r06_memu_embedding | A-06 | The embedding API can handle the configured volume of inputs per batch up to the specified limit without payload size errors. | pending | |
| r06_memu_embedding | A-07 | Network or API errors raised by the OpenAI SDK during embedding creation are handled by the caller rather than the SDK client. | pending | |
| r07_coldguard_tz | A-01 | The CSV input file uses timestamp and temperature column names that can be mapped to standard names. | pending | |
| r07_coldguard_tz | A-02 | Missing or null temperature values in CSV logs are handled by checking for empty string representations and converting them using coercion. | pending | |
| r07_coldguard_tz | A-03 | Temperature values in the CSV log are expressed in degrees Celsius. | pending | |
| r07_coldguard_tz | A-04 | CSV logs are processed as complete single-file dumps rather than streamed batches. | pending | |
| r07_coldguard_tz | A-05 | Timestamps in the log file are strictly increasing and free of out-of-order records or duplicates. | pending | |
| r07_coldguard_tz | A-06 | CSV log files fit entirely into memory and do not exceed memory limits for pandas parsing. | pending | |
| r07_coldguard_tz | A-07 | Errors during CSV file parsing or decoding are caught and converted into ValueError exceptions with descriptive messages. | pending | |
| r07_coldguard_tz | A-08 | JSON log data dictionaries contain timestamps and temperatures_C keys with list values. | pending | |
| r07_coldguard_tz | A-09 | JSON log inputs contain non-null, non-empty lists for timestamps and temperatures. | pending | |
| r07_coldguard_tz | A-10 | JSON temperature values are supplied in degrees Celsius. | pending | |
| r07_coldguard_tz | A-11 | JSON log payloads are received as individual records or request objects rather than continuous streams. | pending | |
| r07_coldguard_tz | A-12 | JSON timestamps are ordered correctly and contain valid chronological sequences. | pending | |
| r07_coldguard_tz | A-13 | JSON payload size is bounded and will not cause memory issues when converted to numpy arrays. | pending | |
| r07_coldguard_tz | A-14 | JSON parsing errors due to missing keys are caught by conditional checks raising ValueError. | pending | |
