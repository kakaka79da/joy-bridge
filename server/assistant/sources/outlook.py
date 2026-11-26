"""Outlook / M365 수집 — Microsoft Graph.

인증은 device code flow를 쓴다. 라즈베리파이처럼 브라우저 없는 기기에서
코드만 받아 휴대폰으로 인증할 수 있어 헤드리스에 적합하다.
"""
import json
import logging
import re

import msal
import requests

from ..config import MS_CLIENT_ID, MS_TENANT, MS_TOKEN_CACHE
from ..db import insert_message

log = logging.getLogger("outlook")
SCOPES = ["Mail.Read"]
GRAPH = "https://graph.microsoft.com/v1.0"


def _cache() -> msal.SerializableTokenCache:
    cache = msal.SerializableTokenCache()
    if MS_TOKEN_CACHE.exists():
        cache.deserialize(MS_TOKEN_CACHE.read_text(encoding="utf-8"))
    return cache


def _save(cache: msal.SerializableTokenCache) -> None:
    if cache.has_state_changed:
        MS_TOKEN_CACHE.write_text(cache.serialize(), encoding="utf-8")


def _token(interactive: bool = False) -> str:
    if not MS_CLIENT_ID:
        raise RuntimeError("MS_CLIENT_ID가 .env에 없습니다.")

    cache = _cache()
    app = msal.PublicClientApplication(
        MS_CLIENT_ID,
        authority=f"https://login.microsoftonline.com/{MS_TENANT}",
        token_cache=cache,
    )

    accounts = app.get_accounts()
    if accounts:
        res = app.acquire_token_silent(SCOPES, account=accounts[0])
        if res and "access_token" in res:
            _save(cache)
            return res["access_token"]

    if not interactive:
        raise RuntimeError(
            "Outlook 토큰이 없습니다. scripts/auth_outlook.py 를 먼저 실행하세요."
        )

    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise RuntimeError(f"device flow 시작 실패: {json.dumps(flow)[:200]}")

    print("\n" + "=" * 60)
    print(flow["message"])          # 접속할 URL과 코드를 화면에 띄운다
    print("=" * 60 + "\n")

    res = app.acquire_token_by_device_flow(flow)
    if "access_token" not in res:
        raise RuntimeError(f"인증 실패: {res.get('error_description', '')[:200]}")
    _save(cache)
    return res["access_token"]


def authenticate() -> None:
    """최초 1회 인증용 — scripts/auth_outlook.py 에서 호출."""
    _token(interactive=True)
    print(f"저장 완료: {MS_TOKEN_CACHE}")


def poll() -> int:
    token = _token()
    r = requests.get(
        f"{GRAPH}/me/mailFolders/inbox/messages",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "$filter": "isRead eq false",
            "$top": 25,
            "$select": "id,subject,from,receivedDateTime,bodyPreview,body",
            "$orderby": "receivedDateTime desc",
        },
        timeout=30,
    )
    r.raise_for_status()

    new = 0
    for m in r.json().get("value", []):
        sender = (m.get("from", {}).get("emailAddress", {}).get("address")
                  or "(알 수 없음)")
        body = m.get("body", {}).get("content") or m.get("bodyPreview", "")
        if m.get("body", {}).get("contentType") == "html":
            body = re.sub(r"<[^>]+>", " ", body)

        if insert_message(
            msg_id=f"outlook:{m['id']}",
            source="outlook",
            sender=sender,
            subject=m.get("subject") or "(제목 없음)",
            body=body.strip(),
            received_at=m.get("receivedDateTime"),
        ):
            new += 1

    log.info("Outlook 신규 %d건", new)
    return new
