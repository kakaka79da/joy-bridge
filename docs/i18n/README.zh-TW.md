[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*通知，送到你想要的地方。*

把 KakaoTalk、簡訊和通訊軟體的通知轉發到 Telegram、Webhook 或你自己的伺服器的**免費開源**應用程式。沒有廣告，沒有期限。

**[⬇ 下載 Android 應用程式 (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 分鐘

1. 安裝 APK（允許「不明來源的應用程式」）
2. 在 Telegram 的 @BotFather → /newbot 建立機器人並複製權杖
3. 在應用程式「01 · 目的地」貼上權杖 → 傳訊息給機器人 →「尋找 chat ID」
4. 在「02」選擇要轉發的應用程式，在「03」允許通知存取權並排除電池最佳化
5. 在「04」傳送測試 → 送達 Telegram 即完成

> 如果顯示「受限制的設定」: 設定 → 應用程式 → Joy Bridge → ⋮ → 允許受限制的設定。應用程式內的教學會一步步引導你。

## iPhone

iOS 不允許讀取其他應用程式的通知，因此**無法轉發 KakaoTalk**。可以用內建的**捷徑**自動化，把訊息（簡訊/iMessage）和郵件傳到 Telegram。

1. 捷徑 → 自動化 → ＋ →「訊息」（或郵件）→ 立即執行
2. 動作「取得 URL 內容」: `https://api.telegram.org/bot<權杖>/sendMessage`，方法 POST，JSON `chat_id` 與 `text`（捷徑輸入 › 寄件人、內容）
3. ⚠ 捷徑內含權杖，請勿分享

→ [Shortcuts guide (English)](../../apple/README.en.md)

## AI 助理伺服器（選用）

可在樹莓派、Linux、macOS 或 Docker 執行，用 AI 為郵件和通知分類、擷取行程並草擬回覆。支援 Hermes、OpenClaw、MCP。除非你本人輸入確認碼，否則絕不寄出郵件。

→ [Server guide (English)](../SERVER.en.md)

---

隱私: 不會傳送任何內容給開發者。通知只會送到你選擇的地方。 · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

如果對你有幫助，請我喝杯咖啡吧。 [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>贊助是自願的，不是購買或訂閱。</sub>

完整文件: [English](../../README.md#english) · [한국어](../../README.md)
