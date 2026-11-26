"""AI 두뇌 — 분류 · 요약 · 일정 추출 · 예상 답변 · 답장 작성.

LLM_PROVIDER
  gemini : Google Gemini REST (키는 x-goog-api-key 헤더로만 — URL에 넣으면 로그로 유출됨)
  openai : OpenAI 호환 /chat/completions (OpenAI, Ollama, LM Studio, vLLM ...)
           Ollama 를 쓰면 메일 내용이 집 밖으로 나가지 않는다.
"""
import json
import logging
import os
import random
import re
import time
from pathlib import Path
from typing import Any

import requests

from .config import (GEMINI_API_KEY, GEMINI_MODEL, LLM_PROVIDER, OPENAI_API_KEY,
                     OPENAI_BASE_URL, OPENAI_MODEL, TIMEZONE, VOICE_SAMPLE_PATH)

log = logging.getLogger("brain")

RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_RETRY = 4

SIGN_KO = os.getenv("MAIL_SIGNATURE", "").replace("\\n", "\n").strip()
SIGN_EN = os.getenv("MAIL_SIGNATURE_EN", "").replace("\\n", "\n").strip()

SYSTEM_PROMPT = """당신은 한국어 개인 비서입니다. 받은 메시지 하나를 분석해 JSON만 출력합니다.

분류 기준(category):
- "schedule" : 날짜/시간/장소가 있어 일정으로 잡아야 하는 것 (회의, 약속, 마감, 출장)
- "action"   : 답변이나 조치가 필요한 것 (질문, 요청, 승인 대기, 확인 요청)
- "news"     : 읽어두면 되는 것 (공지, 뉴스레터, 영수증, 자동발송)
- "ignore"   : 광고, 스팸, 인증번호, 무의미한 알림

출력 스키마 (이 JSON 외에 아무것도 쓰지 마세요):
{
  "category": "schedule|action|news|ignore",
  "urgency": "high|normal|low",
  "summary": "한 줄 요약 (40자 이내, 한국어)",
  "key_points": ["핵심 내용 1", "핵심 내용 2", "핵심 내용 3"],
  "schedule": {"title": "일정 제목", "start": "YYYY-MM-DDTHH:MM 또는 null",
               "end": "YYYY-MM-DDTHH:MM 또는 null", "location": "장소 또는 null",
               "confidence": "high|low"},
  "drafts": [
    {"label": "수락/진행", "text": "실제로 보낼 완성된 답장"},
    {"label": "보류/확인", "text": "실제로 보낼 완성된 답장"}
  ]
}

규칙:
- key_points: 메시지에 실제로 적힌 사실만, 최대 3개, 각 50자 이내, 한국어. ignore면 빈 배열.
- schedule이 아니면 "schedule": null
- 답변·회신이 전혀 필요 없으면 "drafts": null
- 보낸 사람이 no-reply 등 자동 발송 주소면 "drafts": null (대신 key_points에 직접 할 조치를 적는다)
- category가 schedule이어도 상대가 회신(참석 여부, 확인, 승인)을 요구하면 drafts를 반드시 채운다
- drafts는 반드시 2개, 서로 다른 방향(수락 vs 보류), 그대로 보낼 수 있는 완성된 답장
- 이메일 drafts는 인사 → 본문 → 마무리 → 서명. 문자·메신저 drafts는 짧고 자연스럽게, 서명 없이
- drafts의 언어는 원문과 같게 (영어면 영어)
- SIGNATURE_RULE
- 상대적 날짜("내일", "다음 주 화요일")는 '오늘 날짜' 기준 절대 날짜로 변환. 확신이 없으면 confidence "low"
- 원문에 없는 약속·수치·날짜를 지어내지 않는다."""

COMPOSE_PROMPT = """당신은 사용자를 대신해 이메일·메시지 답장을 쓰는 비서입니다.

규칙:
- 사용자의 지시를 최우선으로 따른다.
- 지시와 원문에 없는 약속·날짜·수치·사실을 지어내지 않는다.
- 원문과 같은 언어로 쓴다. 지시가 언어를 정하면 그에 따른다.
- 정중하고 따뜻한 톤. "정성스럽게" 같은 지시가 있으면 감사·배려 표현을 충분히 넣는다.
- 이메일이면 인사 → 본문 → 마무리 → 서명. 문자·메신저면 짧고 자연스럽게, 서명 없이.
- SIGNATURE_RULE
- 이전 초안이 주어지면 그 초안을 지시에 맞게 고친다.
- 답장 본문만 출력한다. 제목, 설명, 따옴표, 마크다운 금지."""


def _signature_rule() -> str:
    if SIGN_KO or SIGN_EN:
        return (f'이메일 서명 — 한국어: "{SIGN_KO or "(이름 없이 끝맺음)"}" / '
                f'영어: "{SIGN_EN or SIGN_KO or "(이름 없이 끝맺음)"}"')
    return "서명은 이름을 지어내지 말고 '감사합니다.' 수준으로 끝맺는다"


def _voice_hint() -> str:
    p = Path(VOICE_SAMPLE_PATH)
    if not p.exists():
        return ""
    txt = p.read_text(encoding="utf-8", errors="ignore").strip()
    return ("\n\n[사용자가 평소 쓰는 문체 샘플]\n" + txt[:2000]
            + "\n위 문체를 흉내 내서 답장을 작성하세요.") if txt else ""


def _system(prompt: str) -> str:
    return prompt.replace("SIGNATURE_RULE", _signature_rule()) + _voice_hint()


def _extract_json(text: str) -> dict[str, Any]:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)   # 추론 모델 사고 과정 제거
    m = re.search(r"\{.*\}", text.strip(), re.S)
    if not m:
        raise ValueError(f"JSON을 찾을 수 없음: {text[:200]}")
    return json.loads(m.group(0))


# ── 공급자별 호출 ─────────────────────────────────────────────────────────────
def _request(url: str, headers: dict, payload: dict, parse) -> str:
    last = ""
    for attempt in range(MAX_RETRY):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=120)
        except requests.RequestException as e:
            last = f"네트워크 오류: {type(e).__name__}"
        else:
            if r.status_code == 200:
                return parse(r.json())
            if r.status_code == 404:
                raise RuntimeError("AI 모델을 찾을 수 없습니다. .env 의 모델 이름을 확인하세요.")
            if r.status_code in (401, 403):
                raise RuntimeError("AI 인증 실패 — API 키를 확인하세요. (키는 로그에 남기지 않음)")
            if r.status_code not in RETRY_STATUS:
                raise RuntimeError(f"AI 오류 HTTP {r.status_code}: {r.text[:200]}")
            last = f"HTTP {r.status_code}"
        log.warning("AI 일시오류(%d/%d) %s — 재시도", attempt + 1, MAX_RETRY, last)
        if attempt < MAX_RETRY - 1:
            time.sleep(2 ** (attempt + 1) + random.uniform(0, 1.5))
    raise RuntimeError(f"AI 재시도 {MAX_RETRY}회 모두 실패 ({last})")


def _gemini(system: str, user: str, temperature: float, want_json: bool) -> str:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY 가 비어 있습니다.")
    cfg: dict[str, Any] = {"temperature": temperature}
    if want_json:
        cfg["responseMimeType"] = "application/json"
    return _request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        {"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"},
        {"systemInstruction": {"parts": [{"text": system}]},
         "contents": [{"role": "user", "parts": [{"text": user}]}],
         "generationConfig": cfg},
        lambda d: d["candidates"][0]["content"]["parts"][0]["text"])


def _openai(system: str, user: str, temperature: float, want_json: bool) -> str:
    headers = {"Content-Type": "application/json"}
    if OPENAI_API_KEY:
        headers["Authorization"] = f"Bearer {OPENAI_API_KEY}"
    payload: dict[str, Any] = {
        "model": OPENAI_MODEL, "temperature": temperature,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}]}
    if want_json:
        payload["response_format"] = {"type": "json_object"}
    return _request(f"{OPENAI_BASE_URL}/chat/completions", headers, payload,
                    lambda d: d["choices"][0]["message"]["content"])


def _llm(system: str, user: str, temperature: float, want_json: bool) -> str:
    if LLM_PROVIDER == "openai":
        return _openai(system, user, temperature, want_json)
    return _gemini(system, user, temperature, want_json)


# ── 공개 함수 ─────────────────────────────────────────────────────────────────
def analyze(*, source: str, sender: str, subject: str, body: str, today: str) -> dict[str, Any]:
    user = (f"오늘 날짜: {today} ({TIMEZONE})\n출처: {source}\n"
            f"보낸사람: {sender}\n제목: {subject}\n본문:\n{body[:4000]}")
    result = _extract_json(_llm(_system(SYSTEM_PROMPT), user, 0.3, True))

    if result.get("category") not in {"schedule", "action", "news", "ignore"}:
        result["category"] = "news"
    if result.get("urgency") not in {"high", "normal", "low"}:
        result["urgency"] = "normal"
    kp = result.get("key_points")
    result["key_points"] = [str(x) for x in kp][:3] if isinstance(kp, list) else []
    return result


def compose_reply(*, source: str, sender: str, subject: str, body: str,
                  instruction: str, today: str, previous: str | None = None) -> str:
    """사용자 지시대로 답장 본문 작성. 발송은 하지 않는다."""
    parts = [f"오늘 날짜: {today} ({TIMEZONE})", f"채널: {source}",
             f"[원문]\n보낸사람: {sender}\n제목: {subject}\n본문:\n{body[:5000]}"]
    if previous:
        parts.append(f"[이전 초안]\n{previous}")
    parts.append(f"[사용자 지시]\n{instruction or '적절하고 정중하게 답장해줘'}")
    text = _llm(_system(COMPOSE_PROMPT), "\n\n".join(parts), 0.5, False)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    return re.sub(r"^```.*?\n|```$", "", text.strip(), flags=re.S).strip()
