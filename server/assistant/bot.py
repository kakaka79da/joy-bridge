"""텔레그램 수신 처리 — 버튼·답장·명령으로 답장 작성 및 발송.  (python -m assistant.bot)

⚠️ getUpdates로 수신하므로 '비서 전용 봇' 토큰이 필요하다.
   같은 토큰을 다른 프로그램(Hermes 등)이 수신 중이면 충돌(409)한다.
   충돌을 감지하면 싸우지 않고 5분씩 물러나며 로그만 남긴다.
   .env 에 REPLY_VIA=bot 일 때만 동작한다 (hermes 모드에선 대기만 한다).
"""
import logging
import os
import re
import sys
import time

import requests

from . import actions, db, notifier
from .config import REPLY_VIA, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(asctime)s [bot] %(levelname)s %(message)s")
log = logging.getLogger("bot")
API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
esc = notifier.esc

HELP = """🤖 <b>비서 사용법</b>

<b>알림에서 바로</b>
• ✉️ 1안/2안 버튼 → 미리보기 → ✅ 발송
• 알림 메시지에 <b>답장(밀어서 답장)</b>으로 지시 → 그대로 작성
  예) <i>내일 오후 3시 가능하다고 정성스럽게</i>

<b>명령</b>
/list — 최근 메시지 목록
/m 번호 — 자세히 보기
/r 번호 지시 — 답장 작성  예) <code>/r 12 감사 인사와 함께 참석한다고</code>
/r 번호 1 — 1안 그대로 미리보기

발송은 항상 <b>✅ 발송</b>을 눌러야만 나갑니다.

/about — 만든 사람 · 후원"""

ABOUT = """🌉 <b>Joy Bridge</b>
제작: <b>mkang</b> · 라이선스: MIT
문의: kakakaminho@gmail.com

💛 이 프로젝트가 도움이 되셨다면 커피 한잔으로 응원해 주세요.
후원금은 앱·서버 유지, 하드웨어 개선, 매뉴얼 제작, 프로젝트 유지에 사용됩니다.

🇰🇷 카카오페이: https://qr.kakaopay.com/Ej8qYaJqu
🌏 Ko-fi: https://ko-fi.com/aurum428
🌏 PayPal.Me: https://paypal.me/aurum428

<i>후원은 자발적인 응원이며, 상품 구매·서비스 계약·유료 구독이 아닙니다.</i>"""


# ── 공통 ──────────────────────────────────────────────────────────────────────
def show_preview(row, body: str, reply_to: int | None = None) -> None:
    res = actions.make_pending(row, body)
    if res["token"] and res["sendable"]:
        mid = notifier.send(notifier.format_preview(row, res["plan"], body), reply_to=reply_to,
                            buttons=[[("✅ 발송", f"s:{res['token']}"),
                                      ("❌ 취소", f"x:{res['token']}")]])
        if mid:
            db.map_tg(mid, row["id"], res["token"])
    elif res["token"]:   # 계획은 세웠지만 받는 사람이 없음
        notifier.send(notifier.format_preview(row, res["plan"], body)
                      + "\n\n❌ 이 메일은 발송할 수 없습니다.", reply_to=reply_to)
    else:
        mid = notifier.send(notifier.format_copy(row, body), reply_to=reply_to)
        if mid:
            db.map_tg(mid, row["id"])


def compose_and_preview(row, instruction: str, previous: str | None = None,
                        reply_to: int | None = None) -> None:
    wait = notifier.send(f"✍️ #{row['num']} 답장을 쓰는 중입니다…", silent=True,
                         reply_to=reply_to)
    try:
        body = actions.compose(row, instruction, previous)
    except Exception as e:
        if wait:
            notifier.edit(wait, f"❌ 작성 실패: {esc(str(e)[:200])}")
        return
    if wait:
        notifier.edit(wait, f"✍️ #{row['num']} 초안 완성")
    show_preview(row, body, reply_to=reply_to)


# ── 버튼 ──────────────────────────────────────────────────────────────────────
def on_callback(cb: dict) -> None:
    data = cb.get("data", "")
    msg = cb.get("message", {})
    msg_id = msg.get("message_id")
    kind, _, rest = data.partition(":")
    try:
        if kind == "d":                       # d:<num>:<idx>  예상 답변 사용
            num, idx = rest.split(":")
            row = actions.find(num)
            ds = actions.drafts(row)
            notifier.answer_callback(cb["id"], f"{int(idx) + 1}안 미리보기")
            show_preview(row, ds[int(idx)]["text"], reply_to=msg_id)

        elif kind == "w":                     # w:<num>  지시 받기
            row = actions.find(rest)
            notifier.answer_callback(cb["id"])
            mid = notifier.send(
                f"✍️ <b>#{row['num']}</b> 어떻게 답장할까요?\n"
                f"이 메시지에 답장으로 지시를 적어주세요.\n"
                f"<i>예) 다음 주 화요일 3시 참석 가능하다고 정성스럽게</i>",
                force_reply=True, reply_to=msg_id)
            if mid:
                db.map_tg(mid, row["id"])

        elif kind == "m":                     # m:<num>  자세히
            row = actions.find(rest)
            notifier.answer_callback(cb["id"])
            mid = notifier.send(notifier.format_detail(row), reply_to=msg_id,
                                buttons=notifier.buttons_for(row))
            if mid:
                db.map_tg(mid, row["id"])

        elif kind == "s":                     # s:<token>  발송
            notifier.answer_callback(cb["id"], "발송 중…")
            try:
                plan = actions.send_token(rest)
            except Exception as e:
                notifier.send(f"❌ 발송 실패: {esc(str(e)[:250])}", reply_to=msg_id)
                return
            notifier.edit(msg_id, esc((msg.get("text") or "")[:3000])
                          + (f"\n\n📱 {esc(plan['note'])}" if plan.get('note') else f"\n\n✅ 발송 완료 → {esc(plan.get('to'))}"))

        elif kind == "x":                     # x:<token>  취소
            actions.cancel_token(rest)
            notifier.answer_callback(cb["id"], "취소했습니다")
            notifier.edit(msg_id, "❌ 취소했습니다. (발송되지 않음)")
        else:
            notifier.answer_callback(cb["id"])
    except (LookupError, IndexError, ValueError) as e:
        notifier.answer_callback(cb["id"], f"오류: {e}")


# ── 텍스트 ────────────────────────────────────────────────────────────────────
def on_message(m: dict) -> None:
    text = (m.get("text") or "").strip()
    mid = m.get("message_id")
    if not text:
        return

    # 1) 알림·미리보기에 '답장'으로 지시
    rep = m.get("reply_to_message")
    if rep and not text.startswith("/"):
        link = db.lookup_tg(rep.get("message_id"))
        if not link:
            notifier.send("이 메시지는 메일과 연결돼 있지 않습니다. /r 번호 지시 를 써 주세요.",
                          reply_to=mid)
            return
        row = db.get_by_id(link["mail_id"])
        previous = None
        if link["token"]:
            p = db.get_pending(link["token"])
            if p and p["status"] == "pending":
                actions.cancel_token(link["token"])   # 고쳐 쓰면 이전 초안은 폐기
                previous = p["body"]
        compose_and_preview(row, text, previous=previous, reply_to=mid)
        return

    cmd, _, arg = text.partition(" ")
    cmd = cmd.split("@")[0].lower()
    arg = arg.strip()

    if cmd in ("/start", "/help"):
        notifier.send(HELP)
    elif cmd == "/about":
        notifier.send(ABOUT)
    elif cmd == "/list":
        rows = db.recent(15)
        lines = ["🗂 <b>최근 메시지</b>", ""] + [
            f"#{r['num']} {notifier.SOURCE_ICON.get(r['source'], '•')} "
            f"{esc(r['sender'])[:16]} — {esc(r['summary'])}" for r in rows]
        notifier.send("\n".join(lines) if rows else "아직 메시지가 없습니다.")
    elif cmd == "/m":
        try:
            row = actions.find(arg)
        except (LookupError, ValueError) as e:
            notifier.send(f"❌ {esc(e)}  (사용법: /m 번호)"); return
        sent = notifier.send(notifier.format_detail(row), buttons=notifier.buttons_for(row))
        if sent:
            db.map_tg(sent, row["id"])
    elif cmd == "/r":
        mm = re.match(r"#?(\d+)\s*(.*)", arg, re.S)
        if not mm:
            notifier.send("사용법: <code>/r 번호 지시</code>  예) /r 12 정성스럽게 감사 인사"); return
        try:
            row = actions.find(mm.group(1))
        except LookupError as e:
            notifier.send(f"❌ {esc(e)}"); return
        rest = mm.group(2).strip()
        ds = actions.drafts(row)
        if rest in ("1", "2") and len(ds) >= int(rest):
            show_preview(row, ds[int(rest) - 1]["text"], reply_to=mid)
        else:
            compose_and_preview(row, rest, reply_to=mid)
    else:
        notifier.send("무엇을 할지 모르겠어요. /help 를 보세요.\n"
                      "답장을 쓰려면 <b>알림 메시지에 답장</b>으로 지시를 적어주세요.",
                      reply_to=mid)


# ── 루프 ──────────────────────────────────────────────────────────────────────
def main() -> None:
    if REPLY_VIA != "bot":
        log.warning("REPLY_VIA=%s — 버튼/답장 수신 기능을 시작하지 않습니다.", REPLY_VIA)
        while True:          # systemd 재시작 폭주 방지용 대기
            time.sleep(3600)

    db.init()
    offset = int(db.get_state("tg_offset", "0") or 0)
    log.info("수신 시작 (허용 chat_id=%s)", TELEGRAM_CHAT_ID)

    while True:
        try:
            r = requests.get(f"{API}/getUpdates", timeout=60, params={
                "offset": offset, "timeout": 50,
                "allowed_updates": '["message","callback_query"]'})
            if r.status_code == 409:
                log.error("다른 프로그램이 이 봇을 수신 중입니다(409). 5분 뒤 재시도.")
                time.sleep(300); continue
            data = r.json()
            if not data.get("ok"):
                log.error("getUpdates 실패: %s", str(data)[:200]); time.sleep(10); continue

            for upd in data["result"]:
                offset = upd["update_id"] + 1
                db.set_state("tg_offset", str(offset))
                cb = upd.get("callback_query")
                msg = upd.get("message")
                chat = str(((cb or {}).get("message") or msg or {}).get("chat", {}).get("id", ""))
                if chat != str(TELEGRAM_CHAT_ID):     # 본인 외에는 무시
                    log.warning("허용되지 않은 chat 무시: %s", chat)
                    continue
                try:
                    on_callback(cb) if cb else on_message(msg)
                except Exception as e:
                    log.exception("처리 오류: %s", e)
                    notifier.send(f"❌ 처리 중 오류: {esc(str(e)[:200])}")
        except requests.RequestException as e:
            log.warning("네트워크 오류: %s", type(e).__name__)
            time.sleep(5)


if __name__ == "__main__":
    main()
