"""메일 답장 발송 — SMTP. 반드시 사용자가 텔레그램에서 '발송'을 눌렀을 때만 호출된다.

계정 정보(아이디·앱 비밀번호)는 IMAP 설정(IMAP_<NAME>_USER/PASS)을 그대로 쓴다.
"""
import email
import imaplib
import logging
import os
import re
import smtplib
import ssl
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import formatdate, getaddresses, make_msgid, parseaddr

from .sources.imap_mail import _accounts

log = logging.getLogger("mailer")

SMTP_PRESETS = {
    "gmail": ("smtp.gmail.com", 465),
    "kakaomail": ("smtp.kakao.com", 465),
    "naver": ("smtp.naver.com", 465),
    "daum": ("smtp.daum.net", 465),
}
DEFAULT_DOMAIN = {"gmail": "gmail.com", "kakaomail": "kakao.com",
                  "naver": "naver.com", "daum": "daum.net"}


def _dec(s) -> str:
    try:
        return str(make_header(decode_header(s or "")))
    except Exception:
        return s or ""


def _account(name: str):
    for n, host, port, user, pw in _accounts():
        if n == name:
            return host, port, user, pw
    return None


def can_send(source: str) -> bool:
    up = source.upper()
    has_smtp = source in SMTP_PRESETS or os.getenv(f"SMTP_{up}_HOST")
    return bool(has_smtp and _account(source))


def _smtp_target(source: str) -> tuple[str, int]:
    up = source.upper()
    preset = SMTP_PRESETS.get(source, (None, 465))
    return (os.getenv(f"SMTP_{up}_HOST") or preset[0],
            int(os.getenv(f"SMTP_{up}_PORT") or preset[1]))


def fetch_headers(source: str, mail_id: str) -> dict[str, str]:
    """원본 메일 헤더를 IMAP에서 다시 읽는다 (스레드 연결·받는사람 확인용)."""
    mid = mail_id.split(":", 1)[1] if ":" in mail_id else ""
    if not (mid.startswith("<") and mid.endswith(">")):
        return {}
    acc = _account(source)
    if not acc:
        return {}
    host, port, user, pw = acc
    try:
        with imaplib.IMAP4_SSL(host, port, timeout=20) as m:
            m.login(user, pw)
            m.select("INBOX", readonly=True)
            _, d = m.search(None, "HEADER", "Message-ID", f'"{mid}"')
            ids = d[0].split()
            if not ids:
                return {}
            _, x = m.fetch(ids[-1], "(BODY.PEEK[HEADER])")
            h = email.message_from_bytes(x[0][1])
            return {k.lower(): _dec(h.get(k, "")) for k in
                    ("From", "Reply-To", "To", "Cc", "Subject", "Message-ID", "References")}
    except Exception as e:
        log.warning("원본 헤더 조회 실패 %s: %s", source, type(e).__name__)
        return {}


def _my_address(source: str, user: str, hdr: dict[str, str]) -> str:
    """보내는 주소. 아이디에 도메인이 없으면 원본 수신자 목록에서 내 주소를 찾는다."""
    override = os.getenv(f"SMTP_{source.upper()}_FROM")
    if override:
        return override
    if "@" in user:
        return user
    for _, addr in getaddresses([hdr.get("to", ""), hdr.get("cc", "")]):
        if addr.lower().split("@")[0] == user.lower():
            return addr
    return f"{user}@{DEFAULT_DOMAIN.get(source, 'kakao.com')}"


def plan_reply(row) -> dict:
    """누구에게, 어떤 제목으로, 어느 계정에서 보낼지 결정. 발송은 하지 않음."""
    source = row["source"]
    hdr = fetch_headers(source, row["id"])
    _, _, user, _ = _account(source)

    to_addr = parseaddr(hdr.get("reply-to") or hdr.get("from") or row["sender"] or "")[1]
    subject = hdr.get("subject") or row["subject"] or ""
    if not subject.lower().startswith(("re:", "답장:")):
        subject = f"Re: {subject}"

    orig_mid = hdr.get("message-id") or (row["id"].split(":", 1)[1]
                                        if ":" in row["id"] else "")
    refs = " ".join(x for x in (hdr.get("references", ""), orig_mid) if x).strip()

    warning = ""
    rcpts = (hdr.get("to", "") + " " + hdr.get("cc", "")).lower()
    if source == "gmail" and "cern.ch" in rcpts:
        warning = "CERN 주소로 받은 메일입니다. 답장은 Gmail 주소로 나갑니다."
    blocked = False
    if not to_addr:
        warning, blocked = "받는 사람 주소를 찾지 못했습니다. 발송할 수 없습니다.", True
    elif re.search(r"no-?reply|do-?not-?reply|mailer-daemon|postmaster", to_addr, re.I):
        warning, blocked = "자동 발송 주소(no-reply)라 답장해도 아무도 읽지 않습니다. 발송을 막았습니다.", True

    return {"account": source, "from": _my_address(source, user, hdr), "to": to_addr,
            "subject": subject, "in_reply_to": orig_mid if orig_mid.startswith("<") else "",
            "references": refs if orig_mid.startswith("<") else "", "warning": warning,
            "blocked": blocked}


def send(plan: dict, body: str) -> None:
    """실제 발송. 실패하면 예외."""
    if not plan.get("to"):
        raise RuntimeError("받는 사람 주소가 없습니다.")
    acc = _account(plan["account"])
    if not acc:
        raise RuntimeError(f"{plan['account']} 계정 정보가 없습니다.")
    _, _, user, pw = acc
    host, port = _smtp_target(plan["account"])

    msg = EmailMessage()
    msg["From"] = plan["from"]
    msg["To"] = plan["to"]
    msg["Subject"] = plan["subject"]
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=plan["from"].split("@")[-1])
    if plan.get("in_reply_to"):
        msg["In-Reply-To"] = plan["in_reply_to"]
        msg["References"] = plan.get("references") or plan["in_reply_to"]
    msg.set_content(body)

    with smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(),
                          timeout=30) as s:
        s.login(user, pw)
        s.send_message(msg)
    log.info("발송 완료: %s → %s", plan["account"], plan["to"])
