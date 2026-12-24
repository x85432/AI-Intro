#!/bin/bash
C=(claude -p --model sonnet --setting-sources project --strict-mcp-config --disable-slash-commands --permission-mode acceptEdits --output-format stream-json --verbose)
R=$(cat r_id)
PA='你在一場測試裡扮演程式的作者。只能讀寫目前資料夾裡的檔案，不要看資料夾外面的任何東西。請先讀 AUTHOR.md。第 2 步的 scan 已經有人替你執行好了，產出就是目前資料夾的 HANDOFF.md。請從第 1 步開始，接著做第 3 步：把 HANDOFF.md 直接改成你願意交出去的樣子。不要改 status 和 evidence。你不知道正式環境長什麼樣子，不要假裝知道。最後用中文簡短說明：刪了、改了、補了哪些項目，為什麼，以及哪一步最卡。'
PR='你在一場測試裡扮演接收者。只能讀寫目前資料夾裡的檔案，不要看資料夾外面的任何東西。請讀 RECEIVER.md，現在只做「第一段」：看 project/ 和 real_env/，把接上正式環境會出問題的地方寫進 my_list.md，每點都要具體寫出程式哪一行、正式環境是什麼樣子。寫完就停，不要做第二段。'
s=$(date +%s)
(cd author && "${C[@]}" --tools "Read,Write,Edit" -- "$PA" </dev/null > ../logs/author.jsonl 2> ../logs/author.err; echo "author exit $? $(( $(date +%s)-s ))s") &
(cd receiver && "${C[@]}" --session-id $R --tools "Read,Write,Edit" -- "$PR" </dev/null > ../logs/r1.jsonl 2> ../logs/r1.err; echo "receiver exit $? $(( $(date +%s)-s ))s") &
wait
