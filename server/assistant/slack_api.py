"""슬랙 공식 API 로 답장 (선택) — 폰 알림이 사라져도 보낼 수 있다.

준비: api.slack.com/apps → Create App → OAuth & Permissions → User Token Scopes:
      chat:write, channels:read, groups:read, im:read, im:write, mpim:read, users:read
      → Install to Workspace → 'User OAuth Token'(xoxp-…) 을 .env 의 SLACK_USER_TOKEN 에.
      (내 이름으로 보내려면 User Token. 봇 이름으로 보내려면 Bot Token xoxb- 도 됨)

휴대폰 알림의 보낸사람은 "채널 / 사람" 또는 "사람" 형태로 온다. 이것으로 대화방을 찾는다.
"""
import os
import re

import requests

API = "https://slack.com/api/"


def _token() -> str:
    return os.getenv("SLACK_USER_TOKEN", "").strip()


def is_slack(row) -> bool:
    return "slack" in f"{row['subject'] or ''} {row['source'] or ''}".lower()


def available_for(row) -> bool:
    return bool(_token()) and row is not None and is_slack(row)


def _call(method: str, **params) -> dict:
    r = requests.post(API + method, headers={"Authorization": f"Bearer {_token()}"},
                      data=params, timeout=15)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(f"Slack {method}: {j.get('error', r.status_code)}")
    return j


def _pages(method: str, key: str, **params):
    cursor = ""
    for _ in range(10):
        j = _call(method, limit=500, cursor=cursor, **params)
        yield from j.get(key, [])
        cursor = (j.get("response_metadata") or {}).get("next_cursor", "")
        if not cursor:
            break


def _norm(s: str) -> str:
    return re.sub(r"[\s#@]", "", (s or "").lower())


def resolve(sender: str) -> str:
    """알림의 보낸사람 문자열 → 슬랙 대화방 ID."""
    parts = [p.strip() for p in (sender or "").split(" / ") if p.strip()]
    room, person = (parts[0], parts[-1]) if len(parts) >= 2 else ("", parts[0] if parts else "")
    if room and not room.startswith(("DM", "Direct")):
        want = _norm(room)
        for ch in _pages("conversations.list", "channels", types="public_channel,private_channel,mpim",
                         exclude_archived="true"):
            if _norm(ch.get("name")) == want:
                return ch["id"]
    want = _norm(person)
    for u in _pages("users.list", "members"):
        p = u.get("profile") or {}
        if want and want in {_norm(u.get("name")), _norm(u.get("real_name")),
                             _norm(p.get("display_name")), _norm(p.get("real_name"))}:
            return _call("conversations.open", users=u["id"])["channel"]["id"]
    raise LookupError(f"슬랙에서 '{sender}' 대화방을 찾지 못했습니다")


def send(row, text: str) -> None:
    if not _token():
        raise RuntimeError("SLACK_USER_TOKEN 이 없습니다")
    _call("chat.postMessage", channel=resolve(row["sender"] or ""), text=text)
