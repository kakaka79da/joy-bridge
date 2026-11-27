"""답장 핵심 동작 — 텔레그램 버튼 봇, 명령줄, AI 에이전트(Hermes·OpenClaw·MCP)가 함께 쓴다.

발송 안전 원칙
- 초안을 만들면 '발송 대기'만 생긴다. 이 단계에서는 절대 발송하지 않는다.
- 버튼 방식: 사람이 ✅ 발송 버튼을 눌러야만 나간다 (send_token).
- 에이전트 방식: 4자리 확인 코드를 서버가 사용자 텔레그램으로 '직접' 보낸다.
  봇이 보낸 메시지는 에이전트에게 보이지 않으므로 AI는 코드를 알 수 없다.
  사용자가 코드를 입력해 줘야만 confirm_and_send 가 통과한다.
  DB에는 코드의 해시만 저장하고, 3번 틀리면 초안을 폐기한다.
- 모든 초안은 30분 뒤 만료, 1회용.
"""
import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from . import brain, db, mailer, phone_reply
from .config import TIMEZONE

PENDING_TTL_MIN = 30
MAX_CODE_TRIES = 3


def today() -> str:
    return datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d (%a)")


def find(num_or_id):
    row = db.get_by_num(int(num_or_id)) if str(num_or_id).lstrip("#").isdigit() \
        else db.get_by_id(num_or_id)
    if row is None and str(num_or_id).lstrip("#").isdigit():
        row = db.get_by_num(int(str(num_or_id).lstrip("#")))
    if not row:
        raise LookupError(f"#{num_or_id} 메시지를 찾을 수 없습니다.")
    return row


def drafts(row) -> list[dict]:
    try:
        return json.loads(row["draft_json"]) if row["draft_json"] else []
    except ValueError:
        return []


def compose(row, instruction: str, previous: str | None = None) -> str:
    return brain.compose_reply(source=row["source"], sender=row["sender"] or "",
                               subject=row["subject"] or "", body=row["body"] or "",
                               instruction=instruction, today=today(), previous=previous)


def make_pending(row, body: str) -> dict:
    """발송 대기 생성. 반환: {sendable, token, code, plan, body}. 발송하지 않음.
    code 는 호출한 쪽에만 돌려준다 — 에이전트 경로에서는 화면에 출력하지 말 것."""
    if not mailer.can_send(row["source"]):
        if phone_reply.can_reply(row):          # 카톡·문자·슬랙 → 휴대폰 알림의 답장 칸으로
            plan = phone_reply.plan(row)
            token, code = db.save_pending(row["id"], body, plan)
            return {"sendable": True, "token": token, "code": code, "plan": plan, "body": body}
        return {"sendable": False, "token": None, "code": None, "plan": None, "body": body}
    plan = mailer.plan_reply(row)
    token, code = db.save_pending(row["id"], body, plan)
    return {"sendable": not plan.get("blocked"), "token": token, "code": code,
            "plan": plan, "body": body}


def _check_alive(p) -> None:
    if p["status"] != "pending":
        raise RuntimeError(f"이미 처리된 초안입니다 (상태: {p['status']}).")
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(p["created_at"])).total_seconds() / 60
    if age > PENDING_TTL_MIN:
        db.set_pending(p["token"], "expired")
        raise RuntimeError("30분이 지나 만료됐습니다. 초안을 다시 만들어 주세요.")


def _deliver(plan: dict, claimed) -> None:
    """메일은 SMTP, 메신저는 휴대폰 답장 칸(또는 슬랙 API)."""
    if plan.get("channel") == "phone":
        phone_reply.dispatch(claimed["mail_id"], plan, claimed["body"])
    else:
        mailer.send(plan, claimed["body"])


def send_token(token: str) -> dict:
    """버튼 방식 발송 (사람이 누른 버튼의 token)."""
    p = db.get_pending(token)
    if not p:
        raise LookupError("해당 발송 대기를 찾을 수 없습니다.")
    _check_alive(p)
    claimed = db.claim_pending(token)
    if not claimed:
        raise RuntimeError("이미 발송 중이거나 처리됐습니다.")
    plan = json.loads(claimed["plan_json"] or "{}")
    try:
        _deliver(plan, claimed)
    except Exception:
        db.set_pending(token, "failed")
        raise
    db.set_pending(token, "sent")
    db.log_sent(claimed["mail_id"], plan.get("account", ""), plan.get("to", ""), plan.get("subject", ""))
    return plan


def confirm_and_send(num: str, code: str) -> dict:
    """에이전트 방식 발송. 사용자가 텔레그램으로 받은 확인 코드를 알려줘야만 통과."""
    row = find(num)
    p = db.latest_pending(row["id"])
    if not p:
        raise LookupError(f"#{row['num']} 에 발송 대기 중인 초안이 없습니다.")
    _check_alive(p)
    if not db.code_matches(p, code):
        tries = db.bump_tries(p["token"])
        if tries >= MAX_CODE_TRIES:
            db.set_pending(p["token"], "cancelled")
            raise PermissionError("확인 코드가 3번 틀려 초안을 폐기했습니다. 다시 작성해 주세요.")
        raise PermissionError(f"확인 코드가 틀렸습니다 ({tries}/{MAX_CODE_TRIES}). "
                              "사용자 텔레그램으로 온 코드를 그대로 받아 입력해야 합니다.")
    return send_token(p["token"])


def cancel_token(token: str) -> None:
    db.set_pending(token, "cancelled")
