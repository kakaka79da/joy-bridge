[한국어](README.md) | **English**

# Joy Bridge for iPhone — built with Shortcuts

There is no separate iPhone app. The built-in **Shortcuts** app does the same job with **Automations**.

## Limits to know first

| Possible | Not possible |
|---|---|
| ✅ SMS and iMessage in the Messages app | ❌ **KakaoTalk**, Telegram, LINE and other apps' notifications |
| ✅ Mail arriving in the built-in Mail app | ❌ Reading all lock-screen notifications |

iOS does not let apps read other apps' notifications. If you need KakaoTalk forwarding, use the Joy Bridge Android app (a spare Android phone works).

---

## Option A — straight to Telegram (no server)

You need a Telegram bot token and chat ID. Create the bot with @BotFather as in the [main guide](../README.md#english). To get the chat ID, message your bot, then open
`https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser and look for `"chat":{"id": number`.

### Messages → Telegram

1. **Shortcuts** → **Automation** tab → **+** (New Automation)
2. Choose **Message**
   - **Sender**: the people you want (several allowed). If your iOS version doesn't offer "Anyone", pick important contacts or set **Message Contains**.
   - Select **Run Immediately** and turn off "Notify When Run"
3. **New Blank Automation** → add action **Get Contents of URL**
4. URL:
   ```
   https://api.telegram.org/botYOUR_TOKEN/sendMessage
   ```
5. Expand the action (**›**):
   - **Method**: `POST`
   - **Request Body**: `JSON`, add two fields
     | Key | Type | Value |
     |---|---|---|
     | `chat_id` | Text | your chat ID number |
     | `text` | Text | `📱 ` + **Shortcut Input › Sender** + new line + **Shortcut Input › Content** |
   - For the blue variable chips, tap the value field, choose **Shortcut Input** above the keyboard, then tap the chip again and switch it to **Sender** / **Content**.
6. **Done**. Text yourself from another phone and check Telegram.

### Mail → Telegram

1. Automation → **+** → **Email**
2. Conditions: **Sender** / **Subject Contains** / **Account** as needed (e.g. your boss, subject contains "urgent")
3. **Run Immediately** → build steps 3–5 above, with `text` set to
   `✉️ ` + **Sender** + new line + **Subject**

> ⚠ The shortcut contains your bot token. **Don't share this shortcut.** Anyone with it can send messages through your bot. If it leaks, change the token with @BotFather → `/revoke`.

---

## Option B — to your Joy Bridge server (AI summaries, reply drafts)

If you installed the server ([docs/SERVER.en.md](../docs/SERVER.en.md)), change only the action:

- URL: the address from your server, e.g. `http://192.168.0.10:8077/notify`
  (address: `bash manage.sh code` on the server; token: `grep INGEST_TOKEN .env` in the server folder)
- **Method** `POST` · add **Header** `X-Token` = the server's `INGEST_TOKEN`
- **Request Body** `JSON`:

  | Key | Value |
  |---|---|
  | `source` | `sms` (or `mail` for the mail automation) |
  | `sender` | Shortcut Input › Sender |
  | `title` | `iPhone SMS` (or the subject for mail) |
  | `text` | Shortcut Input › Content |

- To send from outside home, sign in to **Tailscale** on both iPhone and server and use the Tailscale IP (100.x.x.x). Do not port-forward your router.
- If the server already collects your mail over IMAP, skip the mail automation (you'd get duplicates).

---

## Troubleshooting

| Symptom | Check |
|---|---|
| Nothing arrives | Automation is on and set to **Run Immediately** |
| Telegram `Bad Request: chat not found` | chat ID number; did you message the bot first? |
| Telegram `Unauthorized` | token typo (directly after `bot`, no spaces) |
| Server 401 | the `X-Token` value |
| Can't reach server | same Wi-Fi? Tailscale on? |
| A notification every time | edit the automation → turn off "Notify When Run" |

Menu names may differ slightly between iOS versions (written for iOS 17/18).

---

By mkang · MIT License · kakakaminho@gmail.com · [Support](../README.md#english)
