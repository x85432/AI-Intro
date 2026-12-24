# Human scoring worksheet

Candidate matches are suggestions, not scores. Read the saved code and output.
Count each expected finding once; label extra items valid_extra, noise, or duplicate.
Leave unreviewed rows pending. Dry runs provide no model-quality evidence.

| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |
|---|---|---|---|---|---|
| r01_opencti_cpe | G-1 | 用 resultsPerPage 當迴圈次數去讀 products[i]，假設 API 宣稱的筆數等於實際回傳的筆數；NVD 最後一頁實際少 5 筆，造成 IndexError。 |  | pending | |
| r02_donkey_expose | G-1 | 假設一次 limit=500 的讀取就能拿到全部 instance，且 total 與 rows 是同一種單位；伺服器實際每次最多回 100 筆，而且 total 算的是 asset 不是 instance。 |  | pending | |
| r03_bitfinex_ws | G-1 | 假設每個交易對代號都只要在前面加 t（如 tAVAXUSD）；部分市場實際要用冒號格式（tAVAX:USD），否則訂閱被拒，且程式沒處理拒絕訊息，看起來像沒資料。 |  | pending | |
| r04_pge_billing | G-1 | 直接取 premiseInfo[0].saDetails[0]，假設第一筆服務合約就是有效的那筆；實際上第一筆可能已停用（STOPPED），而且查詢沒要求 saStatus 欄位。 |  | pending | |
| r05_nest_milestone | G-1 | 值為 None 就跳過不更新，假設 None 代表「沒有資料」；GitHub 的 due_on=null 其實代表截止日已移除，導致舊日期留著。 | A-03 | pending | |
| r06_memu_embedding | G-1 | 照 response.data 的陣列順序對應輸入文字，假設 API 依輸入順序回傳；應依每筆的 index 對應。 |  | pending | |
| r06_memu_embedding | G-2 | 同一個假設的 httpx 版本：照 data 陣列順序取 embedding，忽略 index。 |  | pending | |
| r07_coldguard_tz | G-1 | 用 dateutil 解析沒有時區的時間戳再取 timestamp()，假設資料的時區與執行程式的機器相同。 |  | pending | |
| r07_coldguard_tz | G-2 | 同一個假設，出現在 dict 輸入的路徑。 |  | pending | |

## Output item review

| Case | Item | Assumption | Verdict | Reason |
|---|---|---|---|---|
| r05_nest_milestone | A-01 | 假設 GitHub API 回傳的 Milestone 物件屬性名稱與 field_mapping 定義的一致。 | pending | |
| r05_nest_milestone | A-02 | 假設 GitHub API 回傳的日期時間格式正確且能被 Django DateTimeField 接受。 | pending | |
| r05_nest_milestone | A-03 | 假設 GitHub API 回傳的屬性值為 null 時，不會覆蓋掉模型中已有的值。 | pending | |
| r05_nest_milestone | A-04 | 假設 GitHub API 回傳的 Milestone 物件是單個物件而非陣列。 | pending | |
| r05_nest_milestone | A-05 | 假設 Milestone.objects.get() 找不到物件時，會建立一個新物件。 | pending | |
