#!/usr/bin/env bash
# Joy Bridge 관리 도구 · 제작 mkang · MIT License
#   bash manage.sh status            상태 한눈에
#   bash manage.sh restart | stop    재시작 / 정지
#   bash manage.sh logs [main|ingest|bot]
#   bash manage.sh test              텔레그램·AI 연결 시험
#   bash manage.sh code              휴대폰 앱 설정 코드 다시 받기 (텔레그램)
#   bash manage.sh dashboard         웹 대시보드 주소
#   bash manage.sh mail <종류>       메일 계정 추가 (gmail, naver, daum, kakaomail …)
#   bash manage.sh agent             AI 에이전트 연결 (Hermes · OpenClaw · MCP)
#   bash manage.sh config            설정 마법사 다시 실행
#   bash manage.sh list              최근 메시지
set -uo pipefail
APP="$(cd "$(dirname "$0")" && pwd)"; cd "$APP"
PY="$APP/.venv/bin/python"

case "${1:-status}" in
  status)
    bash scripts/svc.sh status
    PORT=$("$PY" scripts/envtool.py get INGEST_PORT); PORT=${PORT:-8077}
    printf "  %-8s %s\n" "수신" "$(curl -s --max-time 3 http://localhost:$PORT/health || echo 응답없음)"
    "$PY" - <<'PY'
import sqlite3, pathlib
db = pathlib.Path("data/assistant.db")
if db.exists():
    c = sqlite3.connect(db)
    print("  분류  :", dict(c.execute("SELECT COALESCE(category,'대기'), COUNT(*) FROM messages GROUP BY 1").fetchall()))
    print("  출처  :", dict(c.execute("SELECT source, COUNT(*) FROM messages GROUP BY 1").fetchall()))
    try: print("  발송  :", c.execute("SELECT COUNT(*) FROM sent_log").fetchone()[0], "건")
    except sqlite3.OperationalError: pass
PY
    ;;
  restart|stop|start) bash scripts/svc.sh "$1" && echo "완료" ;;
  logs)      bash scripts/svc.sh logs "${2:-main}" ;;
  test)      "$PY" scripts/test_telegram.py; "$PY" scripts/test_brain.py ;;
  code)      "$PY" scripts/app_setup_code.py "${@:2}" ;;
  dashboard) "$PY" scripts/app_setup_code.py --dashboard ;;
  mail)      [ -n "${2:-}" ] || { echo "사용법: bash manage.sh mail gmail"; exit 1; }
             bash scripts/set-mail-account.sh "$2" && bash scripts/svc.sh restart ;;
  agent)     bash agents/install-agent.sh ;;
  config)    "$PY" scripts/configure.py && bash scripts/svc.sh restart ;;
  list)      "$PY" -m assistant.cli list "${2:-15}" ;;
  *)         sed -n '2,13p' "$0" ;;
esac
