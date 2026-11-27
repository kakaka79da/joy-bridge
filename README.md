<p align="center"><sub>🌐 <b>한국어</b> · <a href="#english">English</a> · <a href="docs/i18n/README.ja.md">日本語</a> · <a href="docs/i18n/README.zh-CN.md">简体中文</a> · <a href="docs/i18n/README.zh-TW.md">繁體中文</a> · <a href="docs/i18n/README.es.md">Español</a> · <a href="docs/i18n/README.fr.md">Français</a> · <a href="docs/i18n/README.de.md">Deutsch</a> · <a href="docs/i18n/README.pt-BR.md">Português</a> · <a href="docs/i18n/README.ru.md">Русский</a> · <a href="docs/i18n/README.ar.md">العربية</a> · <a href="docs/i18n/README.he.md">עברית</a> · <a href="docs/i18n/README.vi.md">Tiếng Việt</a> · <a href="docs/i18n/README.id.md">Bahasa Indonesia</a></sub></p>

<p align="center">
  <img src="docs/icon.svg" width="112" alt="Joy Bridge">
</p>

<h1 align="center">Joy Bridge</h1>
<p align="center"><i>알림을, 원하는 곳으로.</i><br>
카카오톡 · 문자 · 메신저 알림을 텔레그램이나 내 서버로 보내 주는 <b>무료 오픈소스</b> 앱 + AI 비서 서버</p>
<p align="center">
  <a href="https://github.com/kakaka79da/joy-bridge/releases/latest"><b>⬇ 안드로이드 앱 받기 (APK)</b></a> ·
  <a href="apple/README.md">아이폰</a> ·
  <a href="docs/SERVER.md">AI 서버</a> ·
  <a href="PRIVACY.md">개인정보</a> ·
  <a href="#english">English</a>
</p>

---

## 무엇을 하나요

```
 📱 휴대폰 알림 ──▶  Joy Bridge  ──▶  ✈ 텔레그램        (가장 쉬움, 서버 불필요)
  카톡·문자·메신저                   ├─▶ 🌐 웹훅          (n8n · Make · Home Assistant)
                                     └─▶ 🖥 Joy 서버      (AI 요약 · 일정 · 답장 초안)
```

- **광고 없음 · 기간 제한 없음 · 무료.** 유료 자동화 앱(MacroDroid 등)의 "알림 전달" 기능을 대신합니다.
- 받은 알림은 **내가 정한 곳으로만** 갑니다. 제작자 서버로는 아무것도 가지 않습니다.
- 앱 안에 **5분 따라하기(튜토리얼)** 가 들어 있습니다.
- **14개 언어** — 한국어 · English · 日本語 · 简体/繁體中文 · Español · Français · Deutsch · Português · Русский · العربية · עברית · Tiếng Việt · Bahasa Indonesia. 휴대폰 언어를 자동으로 따르며, 아랍어·히브리어는 화면이 오른쪽→왼쪽으로 바뀝니다. Android 13+ 는 설정 → 앱 → Joy Bridge → 언어 에서 따로 고를 수도 있습니다.

| 구성 | 누구에게 | 필요한 것 |
|---|---|---|
| **앱만** (텔레그램 직접) | 대부분의 사람 | 안드로이드 폰 + 텔레그램 |
| **앱 + Joy 서버** | AI로 요약·일정·답장 초안까지 원할 때 | 늘 켜 둔 컴퓨터 1대 (라즈베리파이·맥·리눅스·도커) |
| **+ AI 에이전트** | Hermes · OpenClaw · MCP 사용자 | 위 + 에이전트 |
| **아이폰** | iPhone 사용자 | 단축어 앱 (문자·메일만, 카톡 불가) |

---

## 1. 앱만 쓰기 — 5분

1. [Releases](https://github.com/kakaka79da/joy-bridge/releases/latest)에서 `JoyBridge-x.y.z.apk` 를 받아 설치합니다.
   - "출처를 알 수 없는 앱" 허용이 필요합니다. 설치 뒤 다시 꺼 두셔도 됩니다.
2. 앱을 열면 **따라하기**가 시작됩니다. 그대로 따라 하면 끝입니다.
   1. 텔레그램 **@BotFather** → `/newbot` → 봇 토큰 복사
   2. 앱 **01 · 전달 방식** 에 토큰 붙여넣기 → 내 봇에게 아무 말 보내기 → **chat ID 찾기**
   3. **02 · 앱과 규칙** → 보낼 앱 고르기 (카카오톡·문자는 기본 선택)
   4. **03 · 권한** → 알림 접근 허용, 배터리 최적화 제외
   5. **04 · 확인** → 테스트 보내기 → 텔레그램에 도착하면 완료

> **chat ID가 안 찾아질 때**
> - 따라하기 2쪽에서 **① 내 봇 열기 → 텔레그램 아래 '시작' → ② chat ID 자동으로 찾기** 순서로 누르세요. 최대 60초 기다리며 찾습니다.
> - "다른 프로그램이 이 봇을 읽고 있다"고 나오면, 그 봇은 이미 Hermes·OpenClaw·서버 같은 다른 프로그램이 쓰고 있는 것입니다. **@BotFather에서 Joy Bridge 전용 봇을 새로 만드는 것**이 가장 쉽습니다. chat ID를 이미 알고 있다면 칸에 직접 넣어도 됩니다.

> **"제한된 설정" 때문에 알림 접근이 안 켜질 때** (안드로이드 13+)
> 휴대폰 설정 → 애플리케이션 → Joy Bridge → 오른쪽 위 ⋮ → **제한된 설정 허용** → 다시 알림 접근.

### 사용 예시

| 상황 | 설정 |
|---|---|
| 회의 중 **부모님 카톡**만 노트북에서 보기 | 텔레그램 켜기 · 앱: 카카오톡 · 포함 단어: `엄마,아빠` |
| **업무폰 문자**를 집에 두고도 받기 | 업무폰에 설치 · 텔레그램 켜기 · 앱: 메시지 |
| 밤에는 **소리 없이** | 조용한 시간 23 → 7 |
| **인증번호·광고** 빼기 | 제외 단어: `인증번호,(광고)` (기본값) |
| 스마트홈으로 보내기 | 웹훅 켜기 · Home Assistant 웹훅 주소 · 본문 템플릿 |
| 다른 폰에 같은 설정 | 설정 내보내기 → 다른 폰에서 가져오기 (⚠ 토큰 포함, 남에게 보내지 말 것) |

웹훅 본문 템플릿에서 쓸 수 있는 값: `{{app_name}} {{package}} {{source}} {{sender}} {{text}} {{time}} {{quiet}}` (JSON 안전하게 자동 이스케이프)

---

## 2. AI 비서 서버 (선택)

메일(Gmail·카카오·네이버·다음 IMAP)과 휴대폰 알림을 모아 AI가 **분류 · 일정 추출 · 답장 초안 2개**를 만들고 텔레그램으로 알려 줍니다.

```bash
git clone https://github.com/kakaka79da/joy-bridge.git
cd joy-bridge/server
bash install.sh          # 질문에 답하면 끝 — 마지막에 휴대폰용 설정 코드(QR)를 텔레그램으로 보내 줌
```

앱 **01 → Joy Bridge 서버 → 설정 코드 붙여넣기** 로 연결합니다.

- 지원: 라즈베리파이 OS · Ubuntu/Debian · macOS · Docker
- AI: Gemini(무료 키) 또는 **내 컴퓨터의 로컬 LLM**(Ollama 등 OpenAI 호환). 로컬은 **4B 이상** 모델을 권장합니다 (1~2B는 답장 품질이 낮음).
- **메일 발송은 절대 자동으로 하지 않습니다.** 사람이 확인 코드를 직접 말해야만 보냅니다.
- **카톡·문자·슬랙 답장도** 같은 확인 코드로 승인하면, 휴대폰 앱이 그 알림의 '답장' 칸으로 대신 보냅니다 (앱 3.4+).
- 1~2줄 짧은 잡담은 예상 답변 없이 묶음 소식으로 — 중요한 메시지만 바로 알림.

자세한 설치 · 도커 · Hermes/OpenClaw/MCP 연결 · 보안 구조 → **[docs/SERVER.md](docs/SERVER.md)** · [English](docs/SERVER.en.md)

---

## 3. 아이폰

iOS는 다른 앱의 알림을 읽을 수 없어서 **카카오톡은 불가**합니다. 대신 **단축어 자동화**로 문자(iMessage/SMS)와 메일을 텔레그램이나 Joy 서버로 보낼 수 있습니다 → **[apple/README.md](apple/README.md)** · [English](apple/README.en.md)

---

## 보안 · 개인정보

- 앱 권한: **인터넷**과 **알림 접근**만 사용합니다. 연락처·문자 읽기 권한을 요구하지 않습니다.
- 토큰·키는 휴대폰 안(앱 저장소)이나 서버의 `.env`(권한 600)에만 저장됩니다. 저장소에는 비밀값이 없습니다.
- 서버 수신 포트(8077)는 **집 안 네트워크나 Tailscale 안에서만** 여세요. 공유기 포트포워딩으로 인터넷에 열지 마세요.
- 자세히: [PRIVACY.md](PRIVACY.md)

## 직접 빌드

```bash
cd android && ./gradlew assembleRelease     # JDK 17 필요
```
서명 키가 없으면 디버그 서명으로 빌드됩니다 (`~/.joybridge/keystore.properties` 를 찾음).

---

## 만든 사람 · 후원

제작 **mkang** · MIT License · 문의 kakakaminho@gmail.com

이 프로젝트가 도움이 되셨다면 커피 한잔으로 응원해 주세요. 후원금은 앱·서버 유지, 하드웨어 개선, 매뉴얼 제작, 프로젝트 유지에 사용됩니다.

[카카오페이](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>후원은 자발적인 응원이며, 상품 구매·서비스 계약·유료 구독이 아닙니다.</sub>

---

<a id="english"></a>
## English

**Joy Bridge** (app in 14 languages, incl. right-to-left Arabic and Hebrew) forwards Android notifications (KakaoTalk, SMS, Telegram, LINE, WhatsApp, Slack…) to **Telegram**, any **webhook**, or your own **Joy Bridge server** — free, no ads, no time limits.

- **App only:** install the APK from [Releases](https://github.com/kakaka79da/joy-bridge/releases/latest), follow the built-in 5-minute tutorial (create a bot with @BotFather → paste token → find chat ID → choose apps → allow notification access → send a test).
- **AI server (optional):** `cd server && bash install.sh` on a Raspberry Pi, Linux, macOS or Docker. It collects mail (IMAP) and phone notifications, classifies them, extracts schedules and drafts replies with Gemini or a local LLM (4B+ recommended). Works with **Hermes, OpenClaw and MCP** agents. Mail is **never** sent without a one-time code that only the human receives; approved KakaoTalk/SMS/Slack replies are sent by the phone through the notification's Reply box (app 3.4+). See [docs/SERVER.en.md](docs/SERVER.en.md).
- **iPhone:** iOS can't read other apps' notifications (no KakaoTalk), but Shortcuts automations can forward Messages and Mail — see [apple/README.en.md](apple/README.en.md).
- **Privacy:** nothing is sent to the developer. See [PRIVACY.md](PRIVACY.md).

Made by **mkang** · MIT License · kakakaminho@gmail.com · Support: [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428) (voluntary, not a purchase or subscription).
