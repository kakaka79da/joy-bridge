[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*通知，送到你想要的地方。*

把 KakaoTalk、短信和聊天软件的通知转发到 Telegram、Webhook 或你自己的服务器的**免费开源**应用。没有广告，没有期限。

**[⬇ 下载 Android 应用 (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 分钟

1. 安装 APK（允许“未知来源应用”）
2. 在 Telegram 的 @BotFather → /newbot 创建机器人并复制令牌
3. 在应用“01 · 目的地”粘贴令牌 → 给机器人发条消息 → “查找 chat ID”
4. 在“02”选择要转发的应用，在“03”允许通知使用权并排除电池优化
5. 在“04”发送测试 → 到达 Telegram 即完成

> 如果提示“受限设置”: 设置 → 应用 → Joy Bridge → ⋮ → 允许受限设置。应用内教程会一步步引导你。

## iPhone

iOS 不允许读取其他应用的通知，所以**无法转发 KakaoTalk**。可以用系统自带的**快捷指令**自动化，把信息（短信/iMessage）和邮件发到 Telegram。

1. 快捷指令 → 自动化 → ＋ → “信息”（或邮件）→ 立即运行
2. 操作“获取 URL 内容”: `https://api.telegram.org/bot<令牌>/sendMessage`，方法 POST，JSON `chat_id` 和 `text`（快捷指令输入 › 发件人、内容）
3. ⚠ 快捷指令里含有令牌，请勿分享

→ [Shortcuts guide (English)](../../apple/README.en.md)

## AI 助理服务器（可选）

运行在树莓派、Linux、macOS 或 Docker 上，用 AI 对邮件和通知分类、提取日程并起草回复。支持 Hermes、OpenClaw、MCP。除非你本人输入确认码，否则绝不发送邮件。

→ [Server guide (English)](../SERVER.en.md)

---

隐私: 不向开发者发送任何内容。通知只会发到你选择的地方。 · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

如果对你有帮助，请我喝杯咖啡吧。 [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>支持是自愿的，不是购买或订阅。</sub>

完整文档: [English](../../README.md#english) · [한국어](../../README.md)
