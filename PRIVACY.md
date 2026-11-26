# 개인정보 처리방침 · Privacy Policy

_Joy Bridge (안드로이드 앱 `io.github.kakaka79da.joybridge` 및 서버) · 최종 수정 2026-11-27_

## 요약

**Joy Bridge는 제작자에게 아무 정보도 보내지 않습니다.** 광고, 분석(analytics), 추적, 계정, 클라우드가 없습니다.

## 앱이 다루는 정보

| 정보 | 어디서 | 어디로 |
|---|---|---|
| 사용자가 고른 앱의 알림 (앱 이름, 보낸 사람, 내용, 시각) | 안드로이드 알림 접근 권한 | **사용자가 설정한 곳으로만**: 텔레그램 봇 / 웹훅 주소 / 사용자의 Joy 서버 |
| 봇 토큰, chat ID, 웹훅 주소, 서버 토큰, 필터 단어 | 사용자가 입력 | 휴대폰 안 앱 전용 저장소 (백업 꺼짐 `allowBackup=false`) |
| 최근 전송 기록 50건, 실패 시 재전송 대기열 (경로당 최대 200건) | 앱 | 휴대폰 안에만 저장 |

- 고르지 않은 앱의 알림은 읽어도 즉시 버리고 저장·전송하지 않습니다.
- 사용 권한: `INTERNET`, 알림 접근(`BIND_NOTIFICATION_LISTENER_SERVICE`) 뿐입니다.
- 앱을 지우면 위 정보는 모두 지워집니다.

## 제3자

전달 대상은 사용자가 직접 정합니다. 텔레그램을 고르면 알림 내용이 텔레그램(Telegram FZ-LLC) 서버를 거치며 텔레그램의 정책을 따릅니다. 웹훅·서버는 해당 주소 운영자의 정책을 따릅니다.

## 서버 (선택 설치)

- 사용자 자신의 컴퓨터에서 돌아갑니다. 데이터는 그 컴퓨터의 `data/` (SQLite)에 저장됩니다.
- AI 분석에 **Gemini**를 고르면 메시지 내용이 Google API로 전송됩니다. 원치 않으면 로컬 LLM(Ollama 등)을 고르세요.
- 비밀값은 `.env`(권한 600)에만 저장됩니다.
- 메일 발송은 사용자가 텔레그램으로 받은 일회용 확인 코드를 직접 입력해야만 이루어집니다.

## 문의

mkang · kakakaminho@gmail.com

---

**English summary:** Joy Bridge sends nothing to the developer — no ads, analytics, tracking or accounts. Notifications from apps you select are forwarded only to destinations you configure (your Telegram bot, your webhook, or your own server). Settings and a short delivery log stay on the device (backup disabled). If you use the optional server with Gemini, message text is sent to Google's API; choose a local LLM to avoid that. Contact: kakakaminho@gmail.com
