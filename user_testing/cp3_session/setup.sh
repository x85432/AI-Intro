#!/bin/bash
# 建立受測者用的乾淨資料夾（不含答案）。用法：bash setup.sh [目的資料夾]
set -euo pipefail
COMMIT=3d6c44b
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(git -C "$HERE" rev-parse --show-toplevel)"
DEST="${1:-$HOME/handoff_session}"
[ -e "$DEST" ] && { echo "$DEST 已經存在，請換一個路徑。"; exit 1; }
mkdir -p "$DEST"
python3 -m venv "$DEST/.venv"
"$DEST/.venv/bin/pip" install -q --disable-pip-version-check -r "$REPO/requirements.txt"
for role in author receiver; do
  mkdir -p "$DEST/$role/project"
  git -C "$REPO" archive "$COMMIT" handoff CLAUDE.md | tar -x -C "$DEST/$role"
  rm "$DEST/$role/handoff/README.md"
  git -C "$REPO" archive "$COMMIT" examples/stream_demo | tar -x -C "$DEST/$role/project" --strip-components 2 --exclude expected.json
  cp "$HERE/project_README.md" "$DEST/$role/project/README.md"
done
cp "$HERE/AUTHOR.md" "$DEST/author/"
cp "$HERE/RECEIVER.md" "$DEST/receiver/"
# CLAUDE.md 是工具的 prompt，列出檢查類別，會提示接收者。mark 只需要檔案存在。
echo "placeholder" > "$DEST/receiver/CLAUDE.md"
printf '# 第一段\n\n\n# 第二段\n\n' > "$DEST/receiver/my_list.md"
if find "$DEST/author" "$DEST/receiver" \( -name expected.json -o -name OWNER.md -o -name HOST.md -o -name real_env \) | grep -q .; then echo "錯誤：答案檔混進來了"; exit 1; fi
echo "完成：$DEST（工具版本 $COMMIT）"
