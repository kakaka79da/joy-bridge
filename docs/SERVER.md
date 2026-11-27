**한국어** | [English](SERVER.en.md)

# Joy Bridge 서버 — AI 비서

휴대폰 알림(앱)과 메일(IMAP)을 모아 AI가 정리해 텔레그램으로 알려 주는 서버입니다.
**늘 켜 둔 컴퓨터 1대**에 설치합니다: 라즈베리파이 · 리눅스 · macOS · Docker.

```
 [Joy Bridge 앱] ──POST /notify──┐
 [Gmail·카카오·네이버 IMAP] ─────┼─▶ SQLite ─▶ AI 분석 ─▶ 텔레그램 알림 (#번호)
                                 │              ├ 📅 일정  → 날짜·장소 추출
                                 │              ├ ✅ 회신  → 답장 초안 2개
                                 │              └ 📰 소식  → 하루 두 번 묶음
 [대시보드 /dashboard] ◀─────────┘
```

---

## 1. 설치 (리눅스 · 라즈베리파이 · macOS)

```bash
git clone https://github.com/kakaka79da/joy-bridge.git
cd joy-bridge/server
bash install.sh
```

설치 마법사가 묻는 것:

| 질문 | 준비할 것 |
|---|---|
| 텔레그램 봇 토큰 | @BotFather → `/newbot` (앱에서 쓰는 봇과 같아도 됨) |
| chat ID | 자동으로 찾음 — 봇에게 아무 말이나 먼저 보내 두기 |
| AI | ① Gemini — [aistudio.google.com/apikey](https://aistudio.google.com/apikey) 무료 키 · ② 로컬 LLM — Ollama 등 OpenAI 호환 주소 |
| 서명 | 답장 끝에 붙일 이름 (예: `홍길동 드림`) |
| 답장 방식 | ① 텔레그램 버튼 · ② AI 에이전트(Hermes/OpenClaw/MCP) |

끝나면 **휴대폰 앱용 설정 코드와 QR**이 텔레그램으로 옵니다. 앱 → 01 → Joy Bridge 서버 → **설정 코드 붙여넣기**.

메일 계정 추가 (앱 비밀번호 사용):

```bash
bash manage.sh mail gmail        # kakaomail · naver · daum 도 가능
```

> Gmail은 2단계 인증을 켠 뒤 [앱 비밀번호](https://myaccount.google.com/apppasswords)(16자리)를 만들어 넣습니다. 일반 비밀번호는 거부됩니다.

## 2. Docker

```bash
cd joy-bridge/server
cp .env.example .env
docker compose run --rm setup                 # 설정 마법사
# .env 의 PUBLIC_URLS 에 휴대폰이 접속할 주소 (예: http://192.168.0.10:8077/notify)
docker compose up -d
docker compose run --rm setup python scripts/app_setup_code.py   # 휴대폰 설정 코드
```

## 3. 매일 쓰는 명령

| 명령 | 하는 일 |
|---|---|
| `bash manage.sh` | 상태 보기 |
| `bash manage.sh restart` | 다시 시작 (`stop` · `start` 도 있음) |
| `bash manage.sh logs` | 로그 (`logs ingest` · `logs bot`) |
| `bash manage.sh test` | 텔레그램 · AI 연결 시험 |
| `bash manage.sh code` | 휴대폰 설정 코드 다시 받기 |
| `bash manage.sh dashboard` | 대시보드 주소 보기 |
| `bash manage.sh list` | 최근 메시지 목록 |
| `bash manage.sh config` | 설정 다시 하기 |
| `bash manage.sh agent` | AI 에이전트 연결 |

서비스: 리눅스는 systemd 사용자 유닛 `joybridge-{main,ingest,bot}`, macOS는 launchd `io.github.kakaka79da.joybridge.*`.

## 4. 텔레그램에서 쓰는 법 (예시)

알림이 오면 번호가 붙어 있습니다.

```
✅ #25 회신 필요 · 김교수 <prof@example.ac.kr>
   다음 주 화요일 실험 일정 확인 요청
   💬 1안) 네, 화요일 오후 2시 가능합니다 …
   💬 2안) 일정 확인 후 내일까지 회신드리겠습니다 …
```

**버튼 방식**: 알림 아래 `✉️ 1안으로 답장` · `✉️ 2안으로 답장` · `✍️ 직접 지시해서 쓰기` · `📄 자세히` → 받는 사람·제목·본문이 담긴 초안 → `✅ 발송` 을 눌러야만 보냄 (`❌ 취소` 가능).

**AI 에이전트 방식** (Hermes · OpenClaw 등에게 말로):

```
나:  25번 자세히 보여줘
나:  25번에 화요일 3시로 바꿔서 정중하게 답장 써줘
AI:  (초안 표시) 텔레그램으로 온 확인 코드를 '25번에 코드 발송' 형식으로 알려주세요
🔐  #25 발송 확인 코드: K7Q2          ← Joy Bridge가 내 텔레그램으로 직접 보냄
나:  25번에 K7Q2 발송
AI:  발송 완료
```

### 발송 안전장치

- 확인 코드는 서버가 **사용자 텔레그램으로 직접** 보냅니다. AI 에이전트는 코드를 볼 수 없습니다.
- DB에는 코드의 해시만 저장 · **3번 틀리면 초안 폐기** · **30분 지나면 만료** · 한 번만 사용.
- `noreply` 같은 회신 불가 주소로는 초안을 만들지 않고 보내지 않습니다.
- 문자·카톡·슬랙은 아래 **메신저 답장** 방식으로만 나갑니다.

### 메신저 답장 (카톡 · 문자 · 슬랙 — 앱 3.4+)

```
#31 카톡 알림 ─▶ 텔레그램 ─▶ "31번에 알겠다고 답장 써줘" ─▶ 확인 코드 ─▶ "31번에 K7Q2 발송"
                                                          │
          휴대폰 Joy Bridge 앱이 30초 안에 가져가 그 알림의 '답장' 칸으로 전송 ◀┘
                                         └─▶ ✅/❌ 결과를 텔레그램으로 알림
```

- 앱이 알림을 보낼 때 그 알림의 **답장 칸**을 기억해 둡니다 (폰 메모리에만, 300개까지).
- 승인된 답장만 서버 대기열(`phone_outbox`)에 들어가고, 앱이 `GET /replies` 로 가져가 보냅니다.
- **알림이 폰에 남아 있어야** 합니다. PC 카톡에서 읽었거나 알림을 지웠으면 실패하고, 텔레그램에 복사용 문장이 옵니다.
- 15분 안에 폰이 처리하지 못하면 자동으로 취소됩니다 (나중에 엉뚱한 때 나가지 않게).
- 슬랙은 `.env` 에 `SLACK_USER_TOKEN` 을 넣으면 알림이 사라져도 공식 API로 보냅니다 (폰 실패 시 자동 재시도).
- 앱 설정 → Joy Bridge 서버 → **답장 보내기** 스위치로 끌 수 있습니다.

### 짧은 잡담 거르기

카톡·문자의 **1~2줄 짧은 잡담**(80자 이하)은 예상 답변을 만들지 않고 하루 두 번 묶음 소식으로만 보냅니다.
요청·일정·회의·마감·돈·긴급 같은 말이 있거나 AI가 긴급으로 판단하면 평소처럼 바로 알림 + 예상 답변 2개.
기준은 `.env` 의 `CHAT_SHORT_LINES`, `CHAT_SHORT_CHARS` 로 바꿀 수 있습니다.

## 5. AI 에이전트 연결 (Hermes · OpenClaw · MCP)

```bash
bash manage.sh agent
```

- Hermes(`~/.hermes`)·OpenClaw(`~/.openclaw`)가 있으면 `joy-bridge` 스킬을 자동 설치하고 답장 방식을 에이전트로 바꿉니다.
- MCP 지원 에이전트(Claude Desktop 등)는 설정 파일의 `mcpServers` 에 추가:

```json
"joy-bridge": {
  "command": "/절대경로/joy-bridge/server/.venv/bin/python",
  "args": ["-m", "assistant.mcp_server"],
  "cwd": "/절대경로/joy-bridge/server"
}
```

MCP 도구: `joy_list` · `joy_show` · `joy_draft` · `joy_send`(사용자가 준 코드가 있어야만 동작).

> 에이전트 방식에서는 서버의 텔레그램 봇이 메시지를 받지 않습니다 (같은 봇을 에이전트가 쓰면 충돌하므로).

## 6. AI 모델 고르기

| 선택 | 장점 | 주의 |
|---|---|---|
| Gemini `gemini-flash-lite-latest` | 무료 키, 빠름, 한국어 좋음 | 내용이 Google API로 전송됨 · 무료 일일 한도 |
| 로컬 LLM (Ollama `qwen3:4b` 이상) | 내용이 집 밖으로 안 나감 | **4B 이상 권장.** 1~2B는 답장 관점이 뒤바뀌는 등 품질 낮음 · GPU 있으면 8B+ |

로컬 예: `.env` 에 `LLM_PROVIDER=openai` · `OPENAI_BASE_URL=http://localhost:11434/v1` · `OPENAI_MODEL=qwen3:8b`

## 7. 대시보드

`bash manage.sh dashboard` 로 받은 주소(`/dashboard?key=…`)를 휴대폰·PC 브라우저로 엽니다. 최근 30건, 분류 통계, 휴대폰 연결 QR이 보입니다. 키가 틀리면 404. **주소에 열쇠가 들어 있으니 공유하지 마세요.**

## 8. 문제 해결

| 증상 | 확인 |
|---|---|
| 텔레그램이 안 옴 | `bash manage.sh test` · 봇에게 먼저 말을 걸었는지 |
| Gemini 404 | `.env` 의 `GEMINI_MODEL` 을 최신 이름으로 |
| Gemini 429 | 무료 한도 초과 — 내일 풀리거나 로컬 LLM으로 |
| 메일 `AUTHENTICATIONFAILED` | 앱 비밀번호인지, IMAP 사용 설정이 켜졌는지 |
| 앱 → 서버 401 | 설정 코드를 다시 붙여넣기 (`bash manage.sh code`) |
| 앱 → 서버 연결 실패 | 같은 와이파이인지 · 방화벽 8077 · 밖에서는 Tailscale |
| 회사 M365 메일 "Basic authentication is disabled" | 회사 정책상 IMAP 불가 → Outlook 웹에서 Gmail로 자동 전달 설정 |

## 9. 보안

- 비밀값은 `.env`(600)와 `secrets/`(700)에만. 저장소에 올리지 마세요 (`.gitignore` 처리됨).
- 수신 포트 8077은 **집 안 네트워크 또는 Tailscale 안에서만**. 공유기 포트포워딩 금지.
- 앱 → 서버 요청은 `X-Token`(상수 시간 비교)으로 확인합니다.
