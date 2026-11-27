#!/bin/zsh
set -eu
cd -- "${0:A:h}"
if ! command -v node >/dev/null 2>&1 && [[ -x /Applications/ChatGPT.app/Contents/Resources/node ]]; then
  export PATH="/Applications/ChatGPT.app/Contents/Resources:$PATH"
fi
if ! command -v node >/dev/null 2>&1; then echo '请先安装 Node.js 22 或更新版本，再重新打开。'; read -k1; exit 1; fi
if [[ -z "${EXPORT_KEY_FILE:-}" && -f "../少儿教育问卷-导出密钥.key" ]]; then
  export EXPORT_KEY_FILE="$PWD/../少儿教育问卷-导出密钥.key"
fi
echo '启动后，在浏览器打开终端中显示的地址。保持此窗口开启，按 Control+C 停止。'
exec node serve.mjs
