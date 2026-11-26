#!/usr/bin/env bash
# 비서용 텔레그램 봇 토큰 등록 — 입력은 화면에 표시되지 않고 셸 히스토리에도 남지 않음
set -euo pipefail
umask 077
APP="$(cd "$(dirname "$0")/.." && pwd)"; ENV_FILE="$APP/.env"
[ -f "$ENV_FILE" ] || { echo "오류: $ENV_FILE 가 없습니다." >&2; exit 1; }

IFS= read -r -s -p "텔레그램 봇 토큰을 붙여넣고 Enter (입력 숨김): " TOK
printf "\n"
[ -n "$TOK" ] || { echo "오류: 빈 값은 저장하지 않았습니다." >&2; exit 1; }

# 형식 확인 (123456789:AA... )
if ! printf "%s" "$TOK" | grep -qE "^[0-9]{6,12}:[A-Za-z0-9_-]{30,}$"; then
  echo "경고: 토큰 형식이 일반적이지 않습니다. 그래도 저장합니다." >&2
fi

TMP="$(mktemp "${ENV_FILE}.XXXXXX")"
trap "rm -f \"$TMP\"" EXIT
awk -v t="$TOK" "/^TELEGRAM_BOT_TOKEN=/ {print \"TELEGRAM_BOT_TOKEN=\" t; found=1; next} {print} END {if(!found) print \"TELEGRAM_BOT_TOKEN=\" t}" "$ENV_FILE" > "$TMP"
chmod 600 "$TMP"
mv "$TMP" "$ENV_FILE"
trap - EXIT
unset TOK

echo "저장 완료. 이어서 연결을 확인합니다..."
cd "$APP" && .venv/bin/python scripts/test_telegram.py
