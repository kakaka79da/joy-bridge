#!/usr/bin/env bash
# Joy Bridge를 AI 에이전트에 연결 — Hermes · OpenClaw (스킬), MCP 지원 에이전트 (설정 안내)
set -euo pipefail
APP="$(cd "$(dirname "$0")/.." && pwd)"
SKILL="$(dirname "$0")/SKILL.md"
done_any=0
install_skill() {   # 대상폴더 이름
  mkdir -p "$1/joy-bridge"
  sed "s#{{APP}}#$APP#g" "$SKILL" > "$1/joy-bridge/SKILL.md"
  echo "  ✔ $2 스킬 설치: $1/joy-bridge/SKILL.md"; done_any=1
}
[ -d "$HOME/.hermes" ]   && install_skill "$HOME/.hermes/skills"   "Hermes"
[ -d "$HOME/.openclaw" ] && install_skill "$HOME/.openclaw/skills" "OpenClaw"
[ $done_any -eq 1 ] || echo "  · Hermes / OpenClaw 가 설치돼 있지 않아 스킬은 건너뜀"

"$APP/.venv/bin/python" "$APP/scripts/envtool.py" set REPLY_VIA <<< "agent"
echo "  ✔ 답장 방식: AI 에이전트 (확인 코드는 텔레그램으로 사용자에게만 전송)"

cat <<MCP

  MCP 를 지원하는 에이전트(Claude Desktop 등)에 연결하려면 설정 파일의 mcpServers 에 추가:

  "joy-bridge": {
    "command": "$APP/.venv/bin/python",
    "args": ["-m", "assistant.mcp_server"],
    "cwd": "$APP"
  }

  적용:  Hermes  → systemctl --user restart hermes-gateway  (또는 Hermes 재시작)
         OpenClaw→ openclaw gateway 재시작
         그리고   bash manage.sh restart
MCP
