# 溫度趨勢

讀取溫度感測器的資料，判斷目前溫度是上升（`rising`）、下降（`falling`）還是持平（`flat`）。

- `trend.py`：判斷趨勢。每收到一筆資料就呼叫一次 `TrendTracker.update(record)`。
- `simulator.py`：讀 `fixtures/readings.json` 的模擬資料，一筆一筆送進去。

在本機執行：`python simulator.py`。正式環境會改接雲端送來的感測器資料。
