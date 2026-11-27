"""폰 답장 — 카카오톡·문자·슬랙 등 메신저 알림의 '답장' 칸으로 보낸다.

흐름
  1. 휴대폰 앱이 알림을 보낼 때 답장 칸이 있으면 reply_ref(무작위 번호)를 함께 보낸다.
  2. 사용자가 확인 코드로 발송을 승인하면 → 이 모듈이 phone_outbox 에 넣는다 (enqueue).
  3. 앱이 30초마다 GET /replies 로 가져가 그 알림의 답장 칸으로 보내고, 결과를 POST 한다.
  4. 결과(성공·실패)를 텔레그램으로 알린다. 실패하면 슬랙은 공식 API로 한 번 더 시도.

안전
  - 승인(확인 코드)이 끝난 답장만 들어온다. 이 모듈은 새 답장을 만들지 않는다.
  - 폰이 15분 안에 처리하지 못하면 실패로 끝내고 알린다 (나중에 엉뚱하게 나가지 않게).
"""
import logging
from datetime import datetime, timedelta, timezone

from . import db, notifier, slack_api

log = logging.getLogger("phone_reply")

CLAIM_RETRY_SEC = 90      # 폰이 가져가고 결과가 없으면 다시 내줌
MAX_TRIES = 3
EXPIRE_MIN = 15
MAIL_SOURCES = {"gmail", "kakaomail", "naver", "daum", "outlook", "imap", "mail"}

_DDL = """
CREATE TABLE IF NOT EXISTS phone_outbox (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    mail_id    TEXT NOT NULL,
    reply_ref  TEXT,
    body       TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'pending',   -- pending · claimed · sent · failed
    created_at TEXT NOT NULL,
    claimed_at TEXT,
    done_at    TEXT,
    tries      INTEGER NOT NULL DEFAULT 0,
    result     TEXT
);
"""
_ready = False


def init() -> None:
    global _ready
    if _ready:
        return
    with db.conn() as c:
        c.executescript(_DDL)
        try:
            c.execute("ALTER TABLE messages ADD COLUMN reply_ref TEXT")
        except Exception:
            pass   # 이미 있음
    _ready = True


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _row(mail_id: str):
    return db.get_by_id(mail_id)


def ref_of(row) -> str:
    try:
        return (row["reply_ref"] or "").strip()
    except (IndexError, KeyError):
        return ""


def set_ref(mail_id: str, ref: str) -> None:
    """알림을 받을 때마다 최신 답장 칸 번호로 갱신 (같은 대화의 새 알림이 오면 그쪽이 살아 있음)."""
    if not ref:
        return
    init()
    with db.conn() as c:
        c.execute("UPDATE messages SET reply_ref=? WHERE id=?", (ref[:64], mail_id))


def is_chat(row) -> bool:
    return (row["source"] or "").lower() not in MAIL_SOURCES


def can_reply(row) -> bool:
    init()
    return is_chat(row) and (bool(ref_of(row)) or slack_api.available_for(row))


def app_label(row) -> str:
    src = (row["source"] or "").lower()
    return {"kakao": "카카오톡", "sms": "문자"}.get(src, row["subject"] or src or "메신저")


def plan(row) -> dict:
    via = "phone" if ref_of(row) else "slack"
    label = app_label(row)
    return {"channel": "phone", "via": via, "to": row["sender"] or "",
            "from": f"내 휴대폰 · {label}" if via == "phone" else "Slack (내 계정)",
            "subject": f"{label} 답장", "account": row["source"] or "",
            "note": ("휴대폰으로 답장 전송을 요청했습니다. 결과는 텔레그램으로 알려 드립니다."
                     if via == "phone" else "")}


def dispatch(mail_id: str, plan_: dict, body: str) -> str:
    """승인된 답장을 내보낸다. phone → 대기열, slack → 바로 API."""
    init()
    row = _row(mail_id)
    if plan_.get("via") == "slack":
        slack_api.send(row, body)
        _notify(row, True, "Slack API", body)
        return "sent"
    with db.conn() as c:
        c.execute("INSERT INTO phone_outbox(mail_id, reply_ref, body, created_at) VALUES(?,?,?,?)",
                  (mail_id, ref_of(row), body, _now().isoformat()))
    log.info("폰 답장 대기 #%s", row["num"] if row else mail_id)
    return "queued"


def claim(limit: int = 5) -> list[dict]:
    """폰이 가져갈 일감. 결과가 안 온 것은 90초 뒤 다시 내준다 (최대 3번)."""
    init()
    expire()
    retry_before = (_now() - timedelta(seconds=CLAIM_RETRY_SEC)).isoformat()
    jobs = []
    with db.conn() as c:
        rows = c.execute(
            "SELECT * FROM phone_outbox WHERE (status='pending') "
            "OR (status='claimed' AND claimed_at < ? AND tries < ?) ORDER BY id LIMIT ?",
            (retry_before, MAX_TRIES, limit)).fetchall()
        for r in rows:
            c.execute("UPDATE phone_outbox SET status='claimed', claimed_at=?, tries=tries+1 WHERE id=?",
                      (_now().isoformat(), r["id"]))
            jobs.append({"id": r["id"], "ref": r["reply_ref"] or "", "text": r["body"]})
    return jobs


def result(job_id: int, ok: bool, error: str = "") -> bool:
    """폰이 알려 준 결과를 기록하고 텔레그램으로 알린다."""
    init()
    with db.conn() as c:
        r = c.execute("SELECT * FROM phone_outbox WHERE id=?", (job_id,)).fetchone()
        if not r or r["status"] in ("sent", "failed"):
            return False
        c.execute("UPDATE phone_outbox SET status=?, done_at=?, result=? WHERE id=?",
                  ("sent" if ok else "failed", _now().isoformat(), (error or "ok")[:300], job_id))
    row = _row(r["mail_id"])
    if not ok and row is not None and slack_api.available_for(row):
        try:                                   # 슬랙은 공식 API로 한 번 더
            slack_api.send(row, r["body"])
            _notify(row, True, "Slack API (폰 실패 후 재시도)", r["body"])
            return True
        except Exception as e:
            error = f"{error} / Slack API: {e}"
    _notify(row, ok, error, r["body"])
    return True


def expire() -> None:
    """15분 안에 처리 못 한 일감은 실패로 끝낸다 — 나중에 엉뚱한 때 나가지 않게."""
    init()
    before = (_now() - timedelta(minutes=EXPIRE_MIN)).isoformat()
    with db.conn() as c:
        rows = c.execute("SELECT * FROM phone_outbox WHERE status IN ('pending','claimed') AND created_at < ?",
                         (before,)).fetchall()
        for r in rows:
            c.execute("UPDATE phone_outbox SET status='failed', done_at=?, result=? WHERE id=?",
                      (_now().isoformat(), "timeout", r["id"]))
    for r in rows:
        _notify(_row(r["mail_id"]), False,
                "휴대폰이 15분 안에 응답하지 않았습니다 (같은 와이파이·서버 연결·앱 실행 확인)", r["body"])


def _notify(row, ok: bool, info: str, body: str) -> None:
    e = notifier.esc
    num = row["num"] if row is not None else "?"
    who = e(row["sender"] or "") if row is not None else ""
    label = e(app_label(row)) if row is not None else "메신저"
    if ok:
        msg = f"✅ <b>#{num} {label} 답장을 보냈습니다</b> → {who}\n\n{e(body[:300])}"
    else:
        msg = (f"❌ <b>#{num} {label} 답장을 보내지 못했습니다</b> → {who}\n"
               f"이유: {e(_reason(info))}\n\n직접 보내 주세요 (길게 눌러 복사):\n<code>{e(body)}</code>")
    try:
        notifier.send(msg)
    except Exception as ex:
        log.error("결과 알림 실패: %s", ex)


def _reason(err: str) -> str:
    return {
        "gone": "그 알림이 폰에서 사라졌습니다 (읽음 처리·삭제·PC에서 확인)",
        "no_reply_action": "이 알림에는 답장 칸이 없습니다",
        "app_restarted": "Joy Bridge 앱이 다시 시작돼 답장 칸을 잃었습니다 — 새 알림이 오면 다시 가능",
        "send_failed": "앱이 답장을 거부했습니다",
        "timeout": "휴대폰이 응답하지 않았습니다",
    }.get(err, err or "알 수 없음")


# ── 메신저 메시지 거르기 ─────────────────────────────────────────────────────
#   카톡·문자 같은 1~2줄 짧은 일상 대화는 답장 초안을 만들지 않고 묶음 소식으로만.
#   요청·일정·마감·돈·업무처럼 중요한 것(AI가 urgency=high 로 판단하거나 중요 단어 포함)은 그대로.
import os as _os
import re as _re

SHORT_LINES = int(_os.getenv("CHAT_SHORT_LINES", "2"))
SHORT_CHARS = int(_os.getenv("CHAT_SHORT_CHARS", "80"))
IMPORTANT = _re.compile(
    r"요청|부탁|확인\s*(?:좀|부탁|해\s*주|바랍)|회신|답장|답변|마감|기한|까지|일정|회의|미팅|약속|"
    r"계약|견적|송금|입금|결제|청구|비용|금액|\d[\d,]*\s*만?\s*원|긴급|급해|급함|중요|"
    r"\d{1,2}\s*시|\d{1,2}:\d{2}|\d{1,2}\s*월\s*\d{1,2}\s*일|"
    r"urgent|asap|deadline|meeting|invoice|payment|contract|please|could you|can you", _re.I)


def is_short_chat(row) -> bool:
    body = (row["body"] or "").strip()
    lines = [l for l in body.splitlines() if l.strip()]
    return is_chat(row) and len(lines) <= SHORT_LINES and len(body) <= SHORT_CHARS


def triage(row, result: dict) -> dict:
    """짧고 중요하지 않은 메신저 메시지 → 초안 없음, 즉시 알림 대신 묶음 소식."""
    if not is_short_chat(row):
        return result
    if result.get("urgency") == "high" or IMPORTANT.search(row["body"] or ""):
        return result
    result = dict(result)
    result["drafts"] = None
    if result.get("category") == "action":
        result["category"] = "news"
    return result
