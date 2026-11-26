#!/usr/bin/env bash
# 메일 계정 등록 — 비밀번호는 화면/히스토리에 남지 않음, 등록 후 바로 로그인 테스트
#   사용:  set-mail-account.sh gmail | kakaomail | cern
set -euo pipefail
umask 077
NAME="${1:-}"
[ -n "$NAME" ] || { echo "사용법: $0 <gmail|kakaomail|naver|daum|이름>"; exit 1; }
NAME=$(echo "$NAME" | tr 'A-Z' 'a-z'); UP=$(echo "$NAME" | tr 'a-z' 'A-Z')
APP="$(cd "$(dirname "$0")/.." && pwd)"; ENV_FILE="$APP/.env"

read -r -p "[$NAME] 이메일 주소(로그인 ID): " USERID
if [ "$NAME" != "gmail" ] && [ "$NAME" != "kakaomail" ] && [ "$NAME" != "naver" ] && [ "$NAME" != "daum" ]; then
  read -r -p "[$NAME] IMAP 서버 주소: " HOST
else HOST=""; fi
IFS= read -r -s -p "[$NAME] 비밀번호(앱 비밀번호) — 입력 숨김: " PW; printf "\n"
[ -n "$USERID" ] && [ -n "$PW" ] || { echo "빈 값은 저장하지 않습니다."; exit 1; }

APP_NAME="$NAME" APP_UP="$UP" APP_USER="$USERID" APP_HOST="$HOST" APP_PW="$PW" \
"$APP/.venv/bin/python" - "$ENV_FILE" <<'PY'
import os, re, sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
up, name = os.environ["APP_UP"], os.environ["APP_NAME"]
def put(k, v):
    global t
    line = f"{k}={v}"
    t = re.sub(rf"^{k}=.*$", lambda _: line, t, flags=re.M) if re.search(rf"^{k}=", t, re.M) else t.rstrip("\n") + "\n" + line + "\n"
put(f"IMAP_{up}_USER", os.environ["APP_USER"])
pw = os.environ["APP_PW"].strip()
if name == "gmail":
    pw = pw.replace(" ", "")  # 앱 비밀번호는 4칸씩 띄어 표시됨 → 공백 제거
    if len(pw) != 16:
        print(f"⚠️  Gmail 앱 비밀번호는 16자인데 {len(pw)}자입니다. 일반 비밀번호는 IMAP 로그인이 안 됩니다.")
put(f"IMAP_{up}_PASS", pw)
if os.environ["APP_HOST"]:
    put(f"IMAP_{up}_HOST", os.environ["APP_HOST"])
m = re.search(r"^IMAP_ACCOUNTS=(.*)$", t, re.M)
names = [x for x in (m.group(1).split(",") if m else []) if x.strip()]
if name not in names: names.append(name)
put("IMAP_ACCOUNTS", ",".join(names))
p.write_text(t); os.chmod(p, 0o600)
print("저장 완료")
PY
unset PW

echo "로그인 테스트 중..."
cd "$APP" && .venv/bin/python - "$NAME" <<'PY'
import sys, imaplib
from dotenv import load_dotenv; load_dotenv(".env")
from assistant.sources.imap_mail import _accounts
want = sys.argv[1]
for n, host, port, user, pw in _accounts():
    if n != want: continue
    try:
        with imaplib.IMAP4_SSL(host, port, timeout=30) as m:
            m.login(user, pw); m.select("INBOX", readonly=True)
            _, d = m.search(None, "UNSEEN")
            print(f"✅ {n} 로그인 성공 ({host}) — 안 읽은 메일 {len(d[0].split())}통")
    except Exception as e:
        print(f"❌ {n} 실패 ({host}): {str(e)[:150]}")
        sys.exit(1)
PY
