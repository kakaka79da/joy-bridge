"""휴대폰 앱 → 서버 수신 엔드포인트 (문자 · 카카오톡 · 기타 앱 알림) + 웹 대시보드.

휴대폰의 'Joy Bridge' 앱이 알림이 뜰 때마다 POST 한다.
카카오톡은 받은 메시지를 읽는 공식 API가 없어 알림 가로채기가 유일한 경로다.

보안: X-Token 헤더를 검증한다. LAN 또는 Tailscale 안에서만 열고,
      공유기 포트포워딩으로 인터넷에 직접 열지 말 것.
"""
import hashlib
import hmac
import logging
import os
import re
from datetime import datetime, timezone

from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from ..config import INGEST_TOKEN
from ..db import init, insert_message

log = logging.getLogger("ingest")
app = FastAPI(title="assistant-ingest", docs_url=None, redoc_url=None, openapi_url=None)
init()

SOURCE_RE = re.compile(r"^[a-z0-9_.-]{1,40}$")


def _csv(key: str, default: str) -> list[str]:
    return [x.strip() for x in os.getenv(key, default).split(",") if x.strip()]


# 무시 규칙 — .env 에서 바꿀 수 있다 (쉼표 구분)
IGNORE_SENDERS = _csv("INGEST_IGNORE_SENDERS", "")
IGNORE_KEYWORDS = _csv("INGEST_IGNORE_KEYWORDS", "인증번호,인증 번호,verification code,(광고)")


class Notification(BaseModel):
    source: str = Field(..., description="kakao | sms | app | 기타 소문자 식별자")
    sender: str = Field("", max_length=300)
    title: str = Field("", max_length=300, description="앱 이름 또는 알림 제목")
    text: str = Field(..., max_length=20000)
    app: str | None = Field(None, max_length=200, description="안드로이드 패키지 이름 (선택)")
    posted_at: str | None = None
    reply_ref: str | None = Field(None, max_length=64, description="휴대폰 알림 답장 칸 번호 (앱 3.4+)")


def _fingerprint(n: Notification) -> str:
    raw = f"{n.source}|{n.app}|{n.sender}|{n.text}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]


def _should_ignore(n: Notification) -> bool:
    if any(s and s in n.sender for s in IGNORE_SENDERS):
        return True
    blob = f"{n.title} {n.text}".lower()
    return any(k.lower() in blob for k in IGNORE_KEYWORDS)


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(key: str = Query(default="")) -> str:
    want = os.getenv("DASHBOARD_KEY", "").strip()
    if not want or not hmac.compare_digest(key.encode(), want.encode()):
        raise HTTPException(status_code=404)      # 열쇠가 틀리면 존재 자체를 숨긴다
    from ..dashboard import render
    return render()


@app.get("/health")
def health() -> dict[str, str]:
    return {"ok": "true", "service": "assistant-ingest"}


@app.post("/notify")
def notify(n: Notification, x_token: str = Header(default="")) -> dict[str, str]:
    if not INGEST_TOKEN or not hmac.compare_digest(x_token.encode(), INGEST_TOKEN.encode()):
        raise HTTPException(status_code=401, detail="unauthorized")
    source = n.source.strip().lower()
    if not SOURCE_RE.match(source):
        raise HTTPException(status_code=400, detail="invalid source")
    if not n.text.strip():
        return {"status": "empty"}
    if _should_ignore(n):
        return {"status": "ignored"}

    created = insert_message(
        msg_id=f"{source}:{_fingerprint(n)}",
        source=source,
        sender=n.sender or n.title or "(알 수 없음)",
        subject=n.title or source,
        body=n.text.strip(),
        received_at=n.posted_at or datetime.now(timezone.utc).isoformat(),
    )
    if n.reply_ref:
        from .. import phone_reply
        phone_reply.set_ref(f"{source}:{_fingerprint(n)}", n.reply_ref)
    return {"status": "stored" if created else "duplicate"}


class ReplyResult(BaseModel):
    ok: bool
    error: str = Field("", max_length=300)


def _auth(x_token: str) -> None:
    if not INGEST_TOKEN or not hmac.compare_digest(x_token.encode(), INGEST_TOKEN.encode()):
        raise HTTPException(status_code=401, detail="unauthorized")


@app.get("/replies")
def replies(x_token: str = Header(default="")) -> dict:
    """휴대폰 앱이 30초마다 가져가는 승인된 답장 (확인 코드를 통과한 것만 있음)."""
    _auth(x_token)
    from .. import phone_reply
    return {"jobs": phone_reply.claim()}


@app.post("/replies/{job_id}")
def reply_result(job_id: int, r: ReplyResult, x_token: str = Header(default="")) -> dict:
    _auth(x_token)
    from .. import phone_reply
    return {"status": "ok" if phone_reply.result(job_id, r.ok, r.error) else "unknown"}
