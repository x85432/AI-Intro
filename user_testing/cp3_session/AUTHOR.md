# 作者

你用模擬資料寫好了 `project/` 這個小程式，等一下要交給另一位工程師，由對方接上正式環境。你沒看過正式環境。

1. 花 3 分鐘看懂 `project/`。
2. 主持人會幫你開好終端機，請執行：

   ```bash
   ../.venv/bin/python -m handoff scan project/trend.py project/simulator.py -o HANDOFF.md
   ```

3. 打開 `HANDOFF.md`，把它改成你願意交出去的樣子：刪掉沒道理的項目、改掉寫不清楚的、補上漏掉的。補的項目編號用 `H-01`、`H-02`，格式照其他項目。
4. 改好就告訴主持人。最多 10 分鐘。

想到什麼可以直接說出來。沒有對錯，我們測的是工具，不是你。
