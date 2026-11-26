"""IMAP 수집 — Gmail · 카카오메일 · CERN 등 여러 계정을 한 모듈로.

.env 예시
  IMAP_ACCOUNTS=gmail,kakaomail,cern
  IMAP_GMAIL_USER=...        IMAP_GMAIL_PASS=<앱 비밀번호>
  IMAP_KAKAOMAIL_USER=...    IMAP_KAKAOMAIL_PASS=<앱 비밀번호>
  IMAP_CERN_HOST=...         (호스트는 프리셋이 없으면 직접 지정)

읽기 전용: select(readonly=True) + BODY.PEEK → 메일을 '읽음' 처리하지 않는다.
비밀번호는 로그에 절대 남기지 않는다.
"""
import email
import imaplib
import logging
import os
import re
from datetime import datetime, timedelta
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

from ..db import insert_message

log = logging.getLogger("imap")

# 계정 이름 → (호스트, 포트). 없으면 IMAP_<NAME>_HOST 로 지정.
PRESETS = {
    "gmail": ("imap.gmail.com", 993),
    "kakaomail": ("imap.kakao.com", 993),
    "daum": ("imap.daum.net", 993),
    "naver": ("imap.naver.com", 993),
}
FETCH_LIMIT = 25
SINCE_DAYS = int(os.getenv("IMAP_SINCE_DAYS", "2"))


def _accounts():
    names = [n.strip().lower() for n in os.getenv("IMAP_ACCOUNTS", "").split(",")
             if n.strip()]
    for n in names:
        up = n.upper()
        preset = PRESETS.get(n, (None, 993))
        host = os.getenv(f"IMAP_{up}_HOST") or preset[0]
        port = int(os.getenv(f"IMAP_{up}_PORT") or preset[1])
        user = os.getenv(f"IMAP_{up}_USER", "").strip()
        pw = os.getenv(f"IMAP_{up}_PASS", "").strip()
        if not (host and user and pw):
            log.warning("%s: HOST/USER/PASS 중 비어 있는 값이 있어 건너뜀", n)
            continue
        yield n, host, port, user, pw


def _dec(s) -> str:
    try:
        return str(make_header(decode_header(s or "")))
    except Exception:
        return s or ""


def _body(msg) -> str:
    html = ""
    for part in msg.walk() if msg.is_multipart() else [msg]:
        if part.get_content_maintype() == "multipart":
            continue
        if part.get("Content-Disposition", "").startswith("attachment"):
            continue
        ctype = part.get_content_type()
        try:
            payload = part.get_payload(decode=True) or b""
            text = payload.decode(part.get_content_charset() or "utf-8", "ignore")
        except Exception:
            continue
        if ctype == "text/plain" and text.strip():
            return text
        if ctype == "text/html" and not html:
            html = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html)


def poll() -> int:
    total = 0
    for name, host, port, user, pw in _accounts():
        new = 0
        try:
            with imaplib.IMAP4_SSL(host, port, timeout=30) as m:
                m.login(user, pw)
                m.select("INBOX", readonly=True)
                # 안 읽은 메일이 수만 통일 수 있어 최근 N일로 제한
                since = (datetime.now() - timedelta(days=SINCE_DAYS)).strftime("%d-%b-%Y")
                _, data = m.search(None, "UNSEEN", "SINCE", since)
                for num in data[0].split()[-FETCH_LIMIT:]:
                    _, d = m.fetch(num, "(BODY.PEEK[])")
                    if not d or not isinstance(d[0], tuple):
                        continue
                    msg = email.message_from_bytes(d[0][1])
                    mid = (msg.get("Message-ID") or f"{num.decode()}").strip()
                    received = None
                    try:
                        received = parsedate_to_datetime(msg.get("Date")).isoformat()
                    except Exception:
                        pass
                    if insert_message(
                        msg_id=f"{name}:{mid}",
                        source=name,
                        sender=_dec(msg.get("From")) or "(알 수 없음)",
                        subject=_dec(msg.get("Subject")) or "(제목 없음)",
                        body=_body(msg).strip()[:8000],
                        received_at=received,
                    ):
                        new += 1
        except imaplib.IMAP4.error as e:
            # 메시지에 비밀번호는 포함되지 않는다
            log.error("%s IMAP 오류(로그인/권한): %s", name, str(e)[:150])
            continue
        except OSError as e:
            log.error("%s 접속 실패: %s", name, type(e).__name__)
            continue
        log.info("%s 신규 %d건", name, new)
        total += new
    return total
