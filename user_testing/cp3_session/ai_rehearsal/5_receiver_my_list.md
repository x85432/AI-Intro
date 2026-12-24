# 第一段：接上正式環境可能出問題的地方

1. **時間格式不符** — `trend.py:15` 用 `datetime.strptime(record['ts'], '%Y-%m-%d %H:%M:%S')`，是模擬資料 `fixtures/readings.json` 的格式（例如 `"2026-11-23 10:00:00"`，空格分隔、無時區）。但正式環境的 `ts` 是 ISO 8601 帶 `T` 和 `Z`（例如 `real_env/sample.json` 的 `"2026-12-20T03:42:10Z"`），用這個格式字串去 `strptime` 會直接拋 `ValueError`，整個程式會壞掉。

2. **溫度單位不符** — `trend.py:16` 直接把 `record['value']` 存進 window，`simulator.py` 的 fixture 裡 `value` 已經是「°C 的浮點數」（例如 `21.0`）。但正式環境（`real_env/README.md:8`）的 `value` 是整數，單位是 0.1°C（例如 sample.json 的 `231` 代表 23.1°C），沒有除以 10 換算。這會讓 `trend.py:4` 的 `FLAT_THRESHOLD = 0.5` 相對於真實變化量小了 10 倍，導致幾乎每次都被判成 `rising`/`falling`，很難出現 `flat`。

3. **沒處理 `value` 為 `null` 的情況** — `real_env/README.md:8` 說讀取失敗時 `value` 會是 `null`（sample.json 第 4 行 `"value": null` 就是一例），但 `trend.py:16-17` 把 `None` 直接加進 `window` 後做 `sum(self.window)`，`int + None` 會拋 `TypeError`，整個程式當掉。fixture 裡完全沒有出現過 `null`，所以本地測不出這個狀況。

4. **資料到達順序假設錯誤** — `trend.py:21` 的 `minutes = (ts - self.last_ts).total_seconds() / 60` 假設每次呼叫 `update()` 的時間都比上一筆新（往前走）。`simulator.py:10` 也是照 fixture 檔案裡由舊到新的順序逐筆餵進去。但 `real_env/README.md:4-5` 說斷線補送時「最新的資料排在最前面」，sample.json 也是新到舊排列（03:42 → 03:41 → 03:39 → 03:31 → 03:30）。如果照收到的順序直接塞進 `update()`，`minutes` 會變成負的，`change` 的正負號會反過來，`rising`/`falling` 判斷會顛倒。目前專案裡完全沒有「依時間排序後再送入」或「判斷補送方向」的邏輯。

5. **沒有依 `device_id` 分流** — `real_env/README.md:9` 說「每台感測器有自己的 `device_id`」，sample.json 每筆也都帶 `device_id`（`"cold-07"`）。但 `trend.py` 的 `TrendTracker` 是單一全域 `window`/`last_ts`/`last_avg`，`update()` 完全沒有讀取或區分 `record['device_id']`（`trend.py:14-28`），`fixtures/readings.json` 裡也根本沒有 `device_id` 欄位。如果正式環境裡同一條管線會收到多台感測器的資料混在一起，不同裝置的讀數會被塞進同一個 window，趨勢判斷會整個亂掉。

6. **輸入介面不是「一次一筆」而是「一次一個陣列」**

# 第二段：看 HANDOFF.md 清單後新發現的問題

7. **完全沒有錯誤處理，連線層級的問題也會讓整個服務停擺** — `simulator.py:10-12` 的 `for` 迴圈和 `trend.py` 的 `update()` 都沒有 `try/except`，這點我第一段只注意到「資料格式錯會當掉」（點 1、3），但看了 `HANDOFF.md` 的 `H-01` 才想到：正式環境是透過 HTTPS 推送（`real_env/README.md:9`），除了資料本身壞掉之外，還有連線中斷、逾時、甚至同一批資料被重推（webhook 常見的 at-least-once 重試）這類「操作面」的失敗模式，這些完全不是看 `project/` 程式碼或 `real_env/README.md` 能判斷的，必須問正式環境負責人目前有沒有重試/補償機制、接手程式要不要自己處理。這跟我原本著重在「資料格式跟模擬資料不一樣」的角度不同，是看清單才補上的。 — `project/README.md:5` 說「每收到一筆資料就呼叫一次 `update(record)`」，`simulator.py:10-12` 也是用 `for row in rows` 一筆一筆餵、中間還 `time.sleep(1)`。但 `real_env/README.md:4` 說雲端推送「每次是一個 JSON 陣列」，正常只有一筆，但斷線恢復後會把最長 2 小時的資料一次整批送來。目前 `project/` 裡沒有任何程式碼示範「收到陣列後要怎麼拆開、排序、逐筆丟進 `TrendTracker`」，也沒有實際接收 HTTPS 推送的 receiver / endpoint，只有讀本地檔案的 `simulator.py`。`project/README.md:8` 自己也承認「正式環境會改接雲端送來的感測器資料」，代表這段整合邏輯根本還沒寫。
