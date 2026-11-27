"""텔레그램 출력 — 알림 포맷, 버튼, 메시지 편집."""
import html
import json
import logging
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

from .config import (QUIET_END, QUIET_START, REPLY_VIA, TELEGRAM_BOT_TOKEN,
                     TELEGRAM_CHAT_ID, TIMEZONE)

log = logging.getLogger("notifier")
API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

SOURCE_ICON = {"gmail": "📧", "outlook": "📨", "sms": "💬", "kakao": "💛",
               "kakaomail": "📮", "naver": "🟢", "app": "🔔"}
MAIL_SOURCES = {"gmail", "kakaomail", "outlook", "cern"}
MAX_LEN = 3900   # 텔레그램 한도 4096자 여유


def is_quiet_now() -> bool:
    h = datetime.now(ZoneInfo(TIMEZONE)).hour
    if QUIET_START == QUIET_END:
        return False
    if QUIET_START < QUIET_END:
        return QUIET_START <= h < QUIET_END
    return h >= QUIET_START or h < QUIET_END


def _kb(buttons):
    if not buttons:
        return None
    return {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in row]
                                for row in buttons]}


def _call(method: str, payload: dict) -> dict | None:
    try:
        r = requests.post(f"{API}/{method}", json=payload, timeout=20)
        data = r.json()
        if not data.get("ok"):
            log.error("텔레그램 %s 실패: %s", method, str(data)[:200])
            return None
        return data.get("result")
    except (requests.RequestException, ValueError) as e:
        log.error("텔레그램 %s 예외: %s", method, type(e).__name__)
        return None


def send(text: str, *, silent: bool = False, buttons=None,
         reply_to: int | None = None, force_reply: bool = False) -> int | None:
    """전송 성공 시 텔레그램 message_id, 실패 시 None."""
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text[:MAX_LEN], "parse_mode": "HTML",
               "disable_web_page_preview": True, "disable_notification": silent}
    if buttons:
        payload["reply_markup"] = _kb(buttons)
    elif force_reply:
        payload["reply_markup"] = {"force_reply": True,
                                   "input_field_placeholder": "답장 지시를 적어주세요"}
    if reply_to:
        payload["reply_to_message_id"] = reply_to
    res = _call("sendMessage", payload)
    return res.get("message_id") if res else None


def edit(msg_id: int, text: str, buttons=None) -> None:
    payload = {"chat_id": TELEGRAM_CHAT_ID, "message_id": msg_id, "text": text[:MAX_LEN],
               "parse_mode": "HTML", "disable_web_page_preview": True}
    if buttons:
        payload["reply_markup"] = _kb(buttons)
    _call("editMessageText", payload)


def answer_callback(cb_id: str, text: str = "") -> None:
    _call("answerCallbackQuery", {"callback_query_id": cb_id, "text": text[:190]})


def esc(s) -> str:
    return html.escape(str(s or ""), quote=False)


def _points(row) -> list[str]:
    try:
        return json.loads(row["detail_json"] or "{}").get("key_points") or []
    except (ValueError, KeyError, IndexError):
        return []


def _drafts(row) -> list[dict]:
    try:
        return json.loads(row["draft_json"]) if row["draft_json"] else []
    except ValueError:
        return []


def _head(row, title: str) -> list[str]:
    icon = SOURCE_ICON.get(row["source"], "•")
    return [f"{title}  <b>#{row['num']}</b>  {icon} {esc(row['sender'])[:60]}",
            f"<b>{esc(row['subject'])}</b>"]


def _summary_block(row) -> list[str]:
    out = ["", f"📝 {esc(row['summary'])}"]
    for p in _points(row):
        out.append(f"  • {esc(p)}")
    return out


def _draft_block(row) -> list[str]:
    ds = _drafts(row)
    if not ds:
        return []
    out = ["", "— 예상 답변 —"]
    for i, d in enumerate(ds[:2], 1):
        out += [f"<b>{i}안 [{esc(d.get('label'))}]</b>",
                f"<blockquote>{esc(d.get('text'))}</blockquote>"]
    return out


HERMES_MODE = REPLY_VIA == "agent"   # AI 에이전트 방식: 버튼 없음


def buttons_for(row):
    if HERMES_MODE:      # 버튼 신호는 Hermes가 받으므로 표시하지 않는다
        return None
    num = row["num"]
    from . import phone_reply
    if row["source"] in MAIL_SOURCES or phone_reply.can_reply(row):
        rows = []
        if _drafts(row):
            rows.append([("✉️ 1안으로 답장", f"d:{num}:0"), ("✉️ 2안으로 답장", f"d:{num}:1")])
        rows.append([("✍️ 직접 지시해서 쓰기", f"w:{num}"), ("📄 자세히", f"m:{num}")])
        return rows
    return [[("✍️ 답장 문장 만들기", f"w:{num}"), ("📄 자세히", f"m:{num}")]]


FOOTER_HERMES = ("\n\n<i>💡 AI 에이전트에게 '{num}번 메일에 정성스럽게 답장 써줘'처럼 말하세요. "
                 "발송은 이 봇이 따로 보내는 확인 코드를 '{num}번에 코드 발송'으로 입력해야만 됩니다.</i>")
FOOTER_BOT = ("\n\n<i>💡 버튼을 누르거나, 이 메시지에 답장(밀어서 답장)으로 지시를 적으면 "
              "그대로 써 드립니다. 발송은 ✅ 발송 버튼을 눌러야만 됩니다.</i>")
FOOTER = FOOTER_HERMES if HERMES_MODE else FOOTER_BOT


def format_schedule(row: sqlite3.Row) -> str:
    sch = json.loads(row["schedule_json"]) if row["schedule_json"] else {}
    lines = _head(row, "📅 <b>일정</b>")
    if sch.get("title") and sch["title"] != row["subject"]:
        lines.append(f"🗓 {esc(sch['title'])}")
    if sch.get("start"):
        tail = f" ~ {sch['end'][11:16]}" if sch.get("end") else ""
        lines.append(f"🕐 {esc(sch['start'].replace('T', ' '))}{tail}")
    if sch.get("location"):
        lines.append(f"📍 {esc(sch['location'])}")
    if sch.get("confidence") == "low":
        lines.append("⚠️ <i>날짜 해석이 불확실합니다 — 원문 확인 권장</i>")
    lines += _summary_block(row) + _draft_block(row)
    return "\n".join(lines) + FOOTER.format(num=row["num"])


def format_action(row: sqlite3.Row) -> str:
    lines = _head(row, "✅ <b>회신 필요</b>")
    lines += _summary_block(row) + _draft_block(row)
    return "\n".join(lines) + FOOTER.format(num=row["num"])


def format_digest(rows: list[sqlite3.Row]) -> str:
    lines = [f"📰 <b>소식 {len(rows)}건</b>", ""]
    for r in rows[:30]:
        icon = SOURCE_ICON.get(r["source"], "•")
        lines.append(f"#{r['num']} {icon} {esc(r['sender'])[:18]} — {esc(r['summary'])}")
    if len(rows) > 30:
        lines.append(f"\n…외 {len(rows) - 30}건")
    lines.append("\n<i>자세히 보기: /m 번호   답장: /r 번호 지시</i>")
    return "\n".join(lines)


def format_detail(row: sqlite3.Row) -> str:
    lines = _head(row, "📄 <b>자세히</b>")
    if row["received_at"]:
        lines.append(f"🕐 수신 {esc(row['received_at'][:16].replace('T', ' '))}")
    lines += _summary_block(row)
    body = (row["body"] or "").strip()
    if body:
        lines += ["", "— 원문 (앞부분) —", f"<blockquote>{esc(body[:1500])}</blockquote>"]
    lines += _draft_block(row)
    return "\n".join(lines)


def format_preview(row: sqlite3.Row, plan: dict, body: str) -> str:
    lines = [f"📨 <b>발송 미리보기</b>  #{row['num']}",
             f"보내는 계정: {esc(plan.get('from'))}",
             f"받는 사람: <b>{esc(plan.get('to'))}</b>",
             f"제목: {esc(plan.get('subject'))}"]
    if plan.get("warning"):
        lines.append(f"⚠️ {esc(plan['warning'])}")
    lines += ["", f"<blockquote>{esc(body)}</blockquote>", "",
              "<i>✅ 발송을 눌러야만 나갑니다 (30분 후 만료). "
              "고치려면 이 메시지에 답장으로 지시를 적으세요.</i>"]
    return "\n".join(lines)


def format_copy(row: sqlite3.Row, body: str) -> str:
    return "\n".join([
        f"💬 <b>답장 문장</b>  #{row['num']}  ({esc(row['sender'])[:40]})",
        "이 메시지는 답장 칸 정보가 없어 자동으로 보낼 수 없습니다. 아래를 길게 눌러 복사해서 보내세요.",
        "", f"<code>{esc(body)}</code>", "",
        "<i>고치려면 이 메시지에 답장으로 지시를 적으세요.</i>"])
