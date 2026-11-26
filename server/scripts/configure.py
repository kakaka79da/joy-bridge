#!/usr/bin/env python3
"""Joy Bridge 서버 — 설정 마법사 (리눅스 · macOS · Docker 공통).

  python scripts/configure.py        # 질문에 답하면 .env 가 채워진다 (다시 실행해도 안전)

비밀값은 화면에 표시하지 않고(getpass), .env(권한 600)에만 저장한다.
"""
import getpass
import os
import pathlib
import re
import secrets
import sys
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = ROOT / ".env"
B, G, Y, R, N = "\033[1m", "\033[32m", "\033[33m", "\033[31m", "\033[0m"


def ok(s): print(f"  {G}✔{N} {s}")
def warn(s): print(f"  {Y}!{N} {s}")
def err(s): print(f"  {R}✘{N} {s}")
def step(s): print(f"\n{B}▶ {s}{N}")
def ask(q, default=""):
    a = input(f"  {q} " + (f"[{default}] " if default else "")).strip()
    return a or default
def yes(q): return input(f"  {q} [y/N] ").strip().lower().startswith("y")


def env_get(k: str) -> str:
    if not ENV.exists():
        return ""
    m = re.search(rf"^{re.escape(k)}=(.*)$", ENV.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


def env_set(k: str, v: str) -> None:
    t = ENV.read_text(encoding="utf-8") if ENV.exists() else ""
    line = f"{k}={v.strip()}"
    t = re.sub(rf"^{re.escape(k)}=.*$", lambda _: line, t, flags=re.M) if re.search(rf"^{re.escape(k)}=", t, re.M) \
        else t.rstrip("\n") + "\n" + line + "\n"
    ENV.write_text(t, encoding="utf-8")
    os.chmod(ENV, 0o600)


def telegram() -> None:
    step("텔레그램 봇")
    if env_get("TELEGRAM_BOT_TOKEN") and not yes("이미 봇 토큰이 있습니다. 바꿀까요?"):
        ok("기존 봇 사용")
    else:
        print("  텔레그램에서 @BotFather → /newbot 으로 봇을 만들고 토큰을 받으세요.")
        print("  ⚠ 버튼 방식이면 다른 프로그램이 쓰지 않는 '이 서버 전용' 봇이어야 합니다.")
        tok = getpass.getpass("  봇 토큰 붙여넣기 (화면에 안 보임): ").strip()
        r = requests.get(f"https://api.telegram.org/bot{tok}/getMe", timeout=15).json()
        if not r.get("ok"):
            err("토큰이 올바르지 않습니다."); sys.exit(1)
        env_set("TELEGRAM_BOT_TOKEN", tok)
        ok(f"봇 확인: @{r['result']['username']}")

    if env_get("TELEGRAM_CHAT_ID") and not yes("내 텔레그램 ID를 다시 감지할까요?"):
        return
    tok = env_get("TELEGRAM_BOT_TOKEN")
    api = f"https://api.telegram.org/bot{tok}"
    print("  지금 휴대폰 텔레그램에서 그 봇에게 아무 말(예: 안녕)이나 보내세요. 2분 기다립니다…")
    end = time.time() + 120
    while time.time() < end:
        r = requests.get(f"{api}/getUpdates", params={"timeout": 20}, timeout=30).json()
        if not r.get("ok"):
            err(f"감지 실패: {r.get('description')} — 다른 프로그램이 같은 봇을 쓰고 있지 않은지 확인")
            sys.exit(1)
        for u in reversed(r["result"]):
            chat = (u.get("message") or {}).get("chat", {})
            if chat.get("type") == "private":
                requests.get(f"{api}/getUpdates", params={"offset": u["update_id"] + 1}, timeout=15)
                env_set("TELEGRAM_CHAT_ID", str(chat["id"]))
                ok(f"내 텔레그램 ID 감지: {chat['id']} (이 ID의 명령만 받습니다)")
                return
    err("메시지를 받지 못했습니다. 다시 실행하세요."); sys.exit(1)


def ai() -> None:
    step("AI 선택")
    print("  1) Google Gemini  — 무료 키로 시작, 메시지 내용이 Google로 전송됨")
    print("  2) OpenAI 호환     — Ollama(로컬·내용 외부 유출 없음) / OpenAI / LM Studio")
    cur = env_get("LLM_PROVIDER") or "gemini"
    c = ask(f"번호 (엔터 = 그대로 {cur}):")
    if c == "1":
        env_set("LLM_PROVIDER", "gemini")
        k = getpass.getpass("  Gemini API 키 (https://aistudio.google.com/apikey): ").strip()
        if k: env_set("GEMINI_API_KEY", k)
    elif c == "2":
        env_set("LLM_PROVIDER", "openai")
        env_set("OPENAI_BASE_URL", ask("API 주소:", env_get("OPENAI_BASE_URL") or "http://localhost:11434/v1"))
        env_set("OPENAI_MODEL", ask("모델 이름:", env_get("OPENAI_MODEL") or "qwen3:4b"))
        k = getpass.getpass("  API 키 (Ollama면 엔터): ").strip()
        if k: env_set("OPENAI_API_KEY", k)


def reply() -> None:
    step("답장 설정")
    s = ask("메일 서명 (예: 홍길동 드림, 엔터=건너뛰기):", env_get("MAIL_SIGNATURE"))
    if s: env_set("MAIL_SIGNATURE", s)
    s = ask("영문 서명 (예: Best regards,\\nGildong Hong):", env_get("MAIL_SIGNATURE_EN"))
    if s: env_set("MAIL_SIGNATURE_EN", s)
    print("  답장 방식")
    print("   1) 버튼 방식 — 알림의 버튼으로 미리보기·발송 (권장, 이 서버 전용 봇)")
    print("   2) AI 에이전트 방식 — Hermes · OpenClaw · MCP 에이전트와 대화로 처리")
    cur = env_get("REPLY_VIA") or "bot"
    c = ask(f"번호 (엔터 = 그대로 {cur}):")
    if c == "1": env_set("REPLY_VIA", "bot")
    elif c == "2": env_set("REPLY_VIA", "agent")


def keys() -> None:
    if not env_get("INGEST_TOKEN"):
        env_set("INGEST_TOKEN", secrets.token_hex(32)); ok("휴대폰 앱용 수신 토큰 발급")
    if not env_get("DASHBOARD_KEY"):
        env_set("DASHBOARD_KEY", secrets.token_urlsafe(24)); ok("대시보드 열쇠 발급")


def main() -> None:
    if not ENV.exists():
        ENV.write_text((ROOT / ".env.example").read_text(encoding="utf-8"), encoding="utf-8")
        os.chmod(ENV, 0o600); ok(".env 생성")
    keys()
    telegram()
    ai()
    reply()
    print(f"\n{G}설정 완료.{N}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n취소했습니다.")
