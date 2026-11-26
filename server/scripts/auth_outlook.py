#!/usr/bin/env python3
"""Outlook 최초 인증 — Pi에서 바로 실행 가능 (device code flow).

절차
 1. Azure Portal → 앱 등록 → 새 등록
    - 지원 계정: 개인 + 조직 계정
    - '퍼블릭 클라이언트 흐름 허용' 을 '예' 로
    - API 권한: Microsoft Graph → 위임됨 → Mail.Read
 2. 애플리케이션(클라이언트) ID 를 .env 의 MS_CLIENT_ID 에 넣기
 3. 이 스크립트 실행 → 화면의 URL과 코드를 휴대폰에서 입력
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assistant.sources.outlook import authenticate  # noqa: E402

if __name__ == "__main__":
    authenticate()
