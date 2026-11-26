#!/usr/bin/env python3
"""텔레그램 연결 확인 — 설정 직후 가장 먼저 돌려볼 것."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assistant import notifier  # noqa: E402

ok = notifier.send("✅ <b>연결 테스트 성공</b>\n비서가 텔레그램에 접근할 수 있습니다.")
print("전송 성공" if ok else "전송 실패 — 토큰과 chat id를 확인하세요")
sys.exit(0 if ok else 1)
