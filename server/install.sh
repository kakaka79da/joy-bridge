#!/usr/bin/env bash
#==============================================================================
#  Joy Bridge 서버 — 설치 (리눅스 · 라즈베리파이 · macOS)
#  Joy Bridge · 제작 mkang · MIT License · 문의 kakakaminho@gmail.com
#  사용:  bash install.sh        (다시 실행해도 안전 — 기존 설정 유지)
#  Docker 는 docker-compose.yml 과 사용법 문서를 보세요.
#==============================================================================
set -euo pipefail
umask 077
APP="$(cd "$(dirname "$0")" && pwd)"; cd "$APP"
PY="$APP/.venv/bin/python"
G='\033[0;32m'; R='\033[0;31m'; B='\033[1m'; N='\033[0m'
ok()   { echo -e "  ${G}✔${N} $*"; }
err()  { echo -e "  ${R}✘${N} $*"; }
step() { echo -e "\n${B}▶ $*${N}"; }

echo -e "${B}"
echo "  ┌──────────────────────────────────────┐"
echo "  │   Joy Bridge 서버 설치                │"
echo "  └──────────────────────────────────────┘${N}"
echo "  위치: $APP   ($(uname -s))"

step "1/5  파이썬 환경"
command -v python3 >/dev/null || { err "python3 가 없습니다 (macOS: brew install python / 리눅스: sudo apt install python3 python3-venv)"; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' || { err "Python 3.10 이상 필요 (현재 $(python3 -V))"; exit 1; }
if [ "$(uname -s)" = "Linux" ] && ! python3 -c 'import ensurepip' 2>/dev/null; then
  echo "  python3-venv 설치 (관리자 암호가 필요할 수 있음)"; sudo apt-get install -y python3-venv
fi
[ -d .venv ] || python3 -m venv .venv
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet -r requirements.txt
ok "패키지 설치 ($("$PY" -V))"
mkdir -p data secrets logs && chmod 700 secrets

step "2/5  설정 (텔레그램 · AI · 답장 방식)"
"$PY" scripts/configure.py

step "3/5  연결 시험"
"$PY" scripts/test_telegram.py && ok "텔레그램 OK" || { err "텔레그램 전송 실패"; exit 1; }
"$PY" scripts/test_brain.py >/dev/null 2>&1 && ok "AI OK" || echo "  ! AI 시험 실패 — 키·모델 확인 후 'bash manage.sh test'"

step "4/5  메일 계정 (선택)"
echo "  지원: gmail, naver, daum, kakaomail, 그 외 IMAP (앱 비밀번호 필요)"
while read -r -p "  메일 계정을 추가할까요? [y/N] " a && [[ "$a" =~ ^[Yy] ]]; do
  read -r -p "  종류 (gmail/naver/daum/kakaomail/직접입력): " kind
  [ -n "$kind" ] && bash scripts/set-mail-account.sh "$kind" || true
done

step "5/5  자동 실행 등록"
bash scripts/svc.sh install
sleep 3
bash scripts/svc.sh status
"$PY" scripts/app_setup_code.py >/dev/null 2>&1 && ok "휴대폰 앱 설정 코드를 텔레그램으로 보냈습니다"

cat <<EOF

══════════════════════════════════════════════
  설치 완료
══════════════════════════════════════════════
  1) 휴대폰에 Joy Bridge 앱 설치 → 텔레그램으로 온 설정 코드 붙여넣기
  2) 텔레그램 봇에게 /help
  3) 대시보드:  bash manage.sh dashboard
  관리:  bash manage.sh status | restart | logs | test | code | mail

  Joy Bridge · 제작 mkang · MIT · 문의 kakakaminho@gmail.com
  💛 후원: https://qr.kakaopay.com/Ej8qYaJqu (국내) · https://ko-fi.com/aurum428 (해외)
EOF
