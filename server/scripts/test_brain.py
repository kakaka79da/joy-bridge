#!/usr/bin/env python3
"""Gemini 분석 확인 — 샘플 메시지로 분류·일정추출·답변생성을 검증."""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assistant import brain                      # noqa: E402
from assistant.config import TIMEZONE            # noqa: E402

SAMPLES = [
    dict(source="gmail", sender="kim@example.com",
         subject="다음 주 화요일 회의 가능하신가요?",
         body="안녕하세요. 다음 주 화요일 오후 3시에 본사 3층 회의실에서 "
              "프로젝트 중간점검 회의를 하려 합니다. 참석 가능하신지 회신 부탁드립니다."),
    dict(source="kakao", sender="관리사무소",
         subject="카카오톡",
         body="금일 14시부터 16시까지 단수 예정입니다. 양해 부탁드립니다."),
    dict(source="sms", sender="웹발신",
         subject="문자",
         body="[Web발신] 인증번호 [123456] 타인에게 알려주지 마세요."),
]

today = datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d (%a)")
for s in SAMPLES:
    print("=" * 60)
    print(f"입력: [{s['source']}] {s['subject']}")
    try:
        r = brain.analyze(today=today, **s)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"실패: {e}")
