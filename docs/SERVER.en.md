[한국어](SERVER.md) | **English**

# Joy Bridge server — AI assistant

Collects phone notifications (from the app) and mail (IMAP), lets AI organize them, and notifies you on Telegram.
Install it on **one always-on computer**: Raspberry Pi · Linux · macOS · Docker.

```
 [Joy Bridge app] ──POST /notify──┐
 [Gmail · other IMAP] ────────────┼─▶ SQLite ─▶ AI ─▶ Telegram (#number)
                                  │             ├ 📅 schedule → date, place
                                  │             ├ ✅ action   → 2 reply drafts
                                  │             └ 📰 news     → twice-daily digest
 [Dashboard /dashboard] ◀─────────┘
```

## 1. Install (Linux · Raspberry Pi · macOS)

```bash
git clone https://github.com/kakaka79da/joy-bridge.git
cd joy-bridge/server
bash install.sh
```

The wizard asks for:

| Question | What to prepare |
|---|---|
| Telegram bot token | @BotFather → `/newbot` (can be the same bot as the app) |
| chat ID | found automatically — message the bot first |
| AI | ① Gemini — free key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey) · ② local LLM — Ollama or any OpenAI-compatible URL |
| Signature | name appended to replies |
| Reply mode | ① Telegram buttons · ② AI agent (Hermes/OpenClaw/MCP) |

At the end you get the **setup code and QR for the phone app** on Telegram. App → 01 → Joy Bridge server → **Paste setup code**.

Add mail accounts (use app passwords):

```bash
bash manage.sh mail gmail        # also kakaomail · naver · daum
```

> Gmail: turn on 2-step verification and create a 16-character [app password](https://myaccount.google.com/apppasswords). Your normal password is rejected.

## 2. Docker

```bash
cd joy-bridge/server
cp .env.example .env
docker compose run --rm setup                 # setup wizard
# set PUBLIC_URLS in .env to the address your phone can reach, e.g. http://192.168.0.10:8077/notify
docker compose up -d
docker compose run --rm setup python scripts/app_setup_code.py   # phone setup code
```

## 3. Everyday commands

| Command | Does |
|---|---|
| `bash manage.sh` | status |
| `bash manage.sh restart` | restart (`stop` · `start` too) |
| `bash manage.sh logs` | logs (`logs ingest` · `logs bot`) |
| `bash manage.sh test` | test Telegram and AI |
| `bash manage.sh code` | phone setup code again |
| `bash manage.sh dashboard` | show the dashboard URL |
| `bash manage.sh list` | recent messages |
| `bash manage.sh config` | re-run setup |
| `bash manage.sh agent` | connect an AI agent |

Services: systemd user units `joybridge-{main,ingest,bot}` on Linux, launchd `io.github.kakaka79da.joybridge.*` on macOS.

## 4. Using it from Telegram

Each notification carries a number (#25).

**Button mode**: `✉️ Reply with draft 1` · `✉️ Reply with draft 2` · `✍️ Write with instructions` · `📄 Details` → a draft with recipient, subject and body → sent **only** when you tap `✅ Send` (or `❌ Cancel`). Button labels are in Korean in this version.

**AI agent mode** (talk to Hermes, OpenClaw, etc.):

```
You:   show #25 in detail
You:   reply to #25, say Tuesday 3 pm works, politely
Agent: (shows draft) Tell me the code from Telegram as "send #25 with CODE"
🔐     #25 confirmation code: K7Q2      ← sent by Joy Bridge straight to your Telegram
You:   25번에 K7Q2 발송   (send #25 with K7Q2)
Agent: sent
```

### Send safety

- The confirmation code goes **directly to your Telegram**; the AI agent never sees it.
- Only a hash is stored · **3 wrong tries cancel the draft** · **expires in 30 min** · single use.
- No drafts or sends to `noreply` addresses.
- KakaoTalk, SMS and Slack replies go out only through **messenger replies** (below).

### Messenger replies (KakaoTalk · SMS · Slack — app 3.4+)

- When the app forwards a notification it remembers that notification's **Reply box** (in phone memory only, up to 300).
- After you approve a reply with the code, it is queued on the server (`phone_outbox`); the app polls `GET /replies` every 30 s and sends it through the Reply box. ✅/❌ results come back in Telegram.
- The notification must still be on the phone. If it was read elsewhere or dismissed, the reply fails and Telegram shows the text to copy.
- Jobs not handled within 15 minutes are cancelled, so nothing goes out at an unexpected time.
- Slack: set `SLACK_USER_TOKEN` in `.env` to send via the official API even after the notification is gone (also used as a fallback).
- Toggle in the app: Joy Bridge server → **Send replies**.

### Short-chat filter

KakaoTalk/SMS messages of 1–2 short lines (≤ 80 chars) get no reply drafts and go into the twice-daily digest, unless they mention requests, schedules, meetings, deadlines, money or urgency, or the AI marks them urgent. Tune with `CHAT_SHORT_LINES` and `CHAT_SHORT_CHARS`.

## 5. AI agents (Hermes · OpenClaw · MCP)

```bash
bash manage.sh agent
```

- If Hermes (`~/.hermes`) or OpenClaw (`~/.openclaw`) exists, the `joy-bridge` skill is installed and reply mode switches to agent.
- MCP clients (Claude Desktop etc.) — add to `mcpServers`:

```json
"joy-bridge": {
  "command": "/absolute/path/joy-bridge/server/.venv/bin/python",
  "args": ["-m", "assistant.mcp_server"],
  "cwd": "/absolute/path/joy-bridge/server"
}
```

MCP tools: `joy_list` · `joy_show` · `joy_draft` · `joy_send` (works only with a code the user provides).

## 6. Choosing a model

| Choice | Pros | Note |
|---|---|---|
| Gemini `gemini-flash-lite-latest` | free key, fast | message text goes to Google's API · daily free quota |
| Local LLM (Ollama `qwen3:4b` or larger) | nothing leaves your home | **4B+ recommended**; 1–2B models write poor replies · 8B+ with a GPU |

Local example in `.env`: `LLM_PROVIDER=openai` · `OPENAI_BASE_URL=http://localhost:11434/v1` · `OPENAI_MODEL=qwen3:8b`

## 7. Dashboard

Open the URL from `bash manage.sh dashboard` (`/dashboard?key=…`). Shows the last 30 items, stats and the phone QR. A wrong key returns 404. **The URL contains a key — don't share it.**

## 8. Troubleshooting

| Symptom | Check |
|---|---|
| No Telegram messages | `bash manage.sh test` · did you message the bot first? |
| Gemini 404 | update `GEMINI_MODEL` in `.env` |
| Gemini 429 | free quota used up — wait or use a local LLM |
| Mail `AUTHENTICATIONFAILED` | app password? IMAP enabled? |
| App → server 401 | paste the setup code again (`bash manage.sh code`) |
| App can't reach server | same Wi-Fi · firewall port 8077 · Tailscale when away |
| Work M365 "Basic authentication is disabled" | IMAP blocked by policy → auto-forward to Gmail in Outlook web |

## 9. Security

- Secrets live only in `.env` (600) and `secrets/` (700) — both git-ignored.
- Open port 8077 **only on your home network or Tailscale**. Never port-forward.
- App → server requests are checked with `X-Token` (constant-time compare).

Note: server messages and Telegram texts are currently in Korean; contributions for other languages are welcome.
