"""폰 답장 · 짧은 메신저 거르기 통합 시험 — 실제 운영 DB를 쓰지 않도록 서버 폴더를 복사한 곳에서 실행하세요.
   cd <복사본>/server && .venv/bin/python tests/test_phone_reply.py   (텔레그램 발송은 막혀 있음)"""
import json, os, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from assistant import notifier
SENT = []
notifier.send = lambda text, **k: SENT.append(text) or 1          # 실제 텔레그램 발송 막기

from assistant import actions, db, phone_reply, slack_api
from assistant.sources import ingest
from assistant.config import INGEST_TOKEN

ok = 0; bad = 0
def check(name, cond):
    global ok, bad
    print(("  ✔ " if cond else "  ✘ ") + name); ok += bool(cond); bad += (not cond)

db.init(); phone_reply.init()

# 1) 앱이 reply_ref 와 함께 카톡 알림을 보냄
n = ingest.Notification(source="kakao", sender="홍길동", title="카카오톡",
                        text="내일 오후 3시 회의 자료 확인 부탁드려요", reply_ref="ref123abc")
r = ingest.notify(n, x_token=INGEST_TOKEN)
check("알림 저장", r["status"] in ("stored", "duplicate"))
row = db.get_by_id(f"kakao:{ingest._fingerprint(n)}")
check("reply_ref 저장", phone_reply.ref_of(row) == "ref123abc")
check("답장 가능 판정", phone_reply.can_reply(row))

# 2) 초안 → 발송 대기 (아직 안 나감)
res = actions.make_pending(row, "네, 확인하고 오늘 안에 보내드릴게요!")
check("발송 대기 생성 (sendable)", res["sendable"] and res["plan"]["channel"] == "phone" and res["code"])
with db.conn() as c:
    check("승인 전 outbox 비어 있음", c.execute("SELECT COUNT(*) FROM phone_outbox").fetchone()[0] == 0)

# 3) 승인(버튼/확인코드 통과 후 공통 경로) → 폰 대기열
plan = actions.send_token(res["token"])
check("승인 후 note 안내", "휴대폰" in plan.get("note", ""))
try:
    actions.send_token(res["token"]); check("재발송 차단", False)
except Exception:
    check("재발송 차단", True)

# 4) 폰이 가져감 → 바로 다시 물으면 없음
jobs = ingest.replies(x_token=INGEST_TOKEN)["jobs"]
check("폰이 일감 1개 받음", len(jobs) == 1 and jobs[0]["ref"] == "ref123abc" and "확인하고" in jobs[0]["text"])
check("중복 지급 없음", ingest.replies(x_token=INGEST_TOKEN)["jobs"] == [])
try:
    ingest.replies(x_token="wrong"); check("잘못된 토큰 거부", False)
except Exception:
    check("잘못된 토큰 거부", True)

# 5) 폰이 성공 보고 → 텔레그램 ✅
SENT.clear()
ingest.reply_result(jobs[0]["id"], ingest.ReplyResult(ok=True), x_token=INGEST_TOKEN)
check("성공 알림", SENT and "✅" in SENT[-1] and "카카오톡 답장을 보냈습니다" in SENT[-1])
check("결과 두 번 처리 안 함", ingest.reply_result(jobs[0]["id"], ingest.ReplyResult(ok=True), x_token=INGEST_TOKEN)["status"] == "unknown")

# 6) 실패 보고 → ❌ + 복사용 본문
res2 = actions.make_pending(row, "실패 시험 문장"); actions.send_token(res2["token"])
j2 = ingest.replies(x_token=INGEST_TOKEN)["jobs"][0]
SENT.clear()
ingest.reply_result(j2["id"], ingest.ReplyResult(ok=False, error="gone"), x_token=INGEST_TOKEN)
check("실패 알림 + 이유 + 복사 본문", SENT and "❌" in SENT[-1] and "사라졌습니다" in SENT[-1] and "실패 시험 문장" in SENT[-1])

# 7) 15분 넘으면 만료
res3 = actions.make_pending(row, "만료 시험"); actions.send_token(res3["token"])
old = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
with db.conn() as c:
    c.execute("UPDATE phone_outbox SET created_at=? WHERE status='pending'", (old,))
SENT.clear(); phone_reply.expire()
check("만료 처리 + 알림", SENT and "응답하지 않았습니다" in SENT[-1])
check("만료 뒤 폰에 안 줌", ingest.replies(x_token=INGEST_TOKEN)["jobs"] == [])

# 8) 답장 칸 없는 메신저 → 자동 발송 안 함
n2 = ingest.Notification(source="sms", sender="010-0000-0000", title="문자", text="택배가 도착했습니다 확인 부탁")
ingest.notify(n2, x_token=INGEST_TOKEN)
row2 = db.get_by_id(f"sms:{ingest._fingerprint(n2)}")
check("답장 칸 없으면 sendable=False", actions.make_pending(row2, "감사합니다")["sendable"] is False)

# 9) 짧은 메신저 거르기
def fake(src, body):
    return {"source": src, "body": body, "subject": "", "sender": "x", "reply_ref": None}
base = {"category": "action", "urgency": "normal", "drafts": [{"label": "a", "text": "b"}]}
t = phone_reply.triage(fake("kakao", "ㅋㅋ 고마워"), base)
check("짧은 잡담 → 초안 없음·소식", t["drafts"] is None and t["category"] == "news")
t = phone_reply.triage(fake("kakao", "내일 3시 회의 가능하세요?"), base)
check("짧아도 일정/회의 → 유지", t["drafts"] and t["category"] == "action")
t = phone_reply.triage(fake("kakao", "응 알았어"), dict(base, urgency="high"))
check("AI가 긴급(high) → 유지", t["drafts"] is not None)
t = phone_reply.triage(fake("sms", "50,000원 입금 부탁"), base)
check("돈 관련 → 유지", t["drafts"] is not None)
t = phone_reply.triage(fake("gmail", "ok"), base)
check("메일은 손대지 않음", t["drafts"] is not None)
t = phone_reply.triage(fake("kakao", "가\n나\n다\n라 긴 대화가 이어지는 경우는 그대로 둡니다"), base)
check("3줄 이상은 유지", t["drafts"] is not None)

# 10) 슬랙 API (가짜 응답)
os.environ["SLACK_USER_TOKEN"] = "xoxp-test"
calls = []
class R:
    def __init__(s, j): s._j = j; s.status_code = 200
    def json(s): return s._j
def fake_post(url, headers=None, data=None, timeout=None):
    m = url.rsplit("/", 1)[1]; calls.append((m, dict(data or {})))
    if m == "conversations.list": return R({"ok": True, "channels": [{"id": "C1", "name": "기술팀"}]})
    if m == "users.list": return R({"ok": True, "members": [{"id": "U9", "name": "kim", "real_name": "김철수", "profile": {"display_name": "철수"}}]})
    if m == "conversations.open": return R({"ok": True, "channel": {"id": "D9"}})
    if m == "chat.postMessage": return R({"ok": True})
    return R({"ok": False, "error": "unknown"})
slack_api.requests.post = fake_post
srow = {"source": "app", "subject": "Slack", "sender": "#기술팀 / 김철수"}
check("슬랙 사용 가능 판정", slack_api.available_for(srow))
slack_api.send(srow, "확인했습니다"); check("채널 메시지 → C1", calls[-1] == ("chat.postMessage", {"channel": "C1", "text": "확인했습니다"}))
slack_api.send(dict(srow, sender="철수"), "넵"); check("DM → 사용자 찾아 D9", calls[-1][1]["channel"] == "D9")

print(f"\n결과: 통과 {ok} · 실패 {bad}")
sys.exit(1 if bad else 0)
