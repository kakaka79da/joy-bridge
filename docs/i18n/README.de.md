[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Deine Benachrichtigungen, wohin du willst.*

**Kostenlose Open-Source**-App, die Benachrichtigungen von KakaoTalk, SMS und Messengern an Telegram, einen Webhook oder deinen eigenen Server weiterleitet. Ohne Werbung, ohne Zeitlimit.

**[⬇ Android-App herunterladen (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 Minuten

1. APK installieren („Unbekannte Apps“ erlauben)
2. In Telegram @BotFather → /newbot, Token kopieren
3. In „01 · Ziel“ Token einfügen → dem Bot schreiben → „Chat-ID finden“
4. In „02“ Apps wählen; in „03“ Benachrichtigungszugriff erlauben und Akku-Optimierung ausschalten
5. In „04“ Test senden → kommt er in Telegram an, bist du fertig

> Bei „eingeschränkter Einstellung“: Einstellungen → Apps → Joy Bridge → ⋮ → Eingeschränkte Einstellungen zulassen. Die Anleitung in der App führt Schritt für Schritt.

## iPhone

iOS erlaubt kein Lesen fremder Benachrichtigungen – **KakaoTalk geht nicht**. Mit Automationen der App **Kurzbefehle** lassen sich Nachrichten (SMS/iMessage) und Mails an Telegram senden.

1. Kurzbefehle → Automation → + → „Nachricht“ (oder E-Mail) → Sofort ausführen
2. Aktion „Inhalte von URL abrufen“: `https://api.telegram.org/bot<TOKEN>/sendMessage`, Methode POST, JSON `chat_id` und `text` (Kurzbefehleingabe › Absender, Inhalt)
3. ⚠ Der Kurzbefehl enthält deinen Token – nicht teilen

→ [Shortcuts guide (English)](../../apple/README.en.md)

## KI-Assistent-Server (optional)

Läuft auf Raspberry Pi, Linux, macOS oder Docker: Die KI sortiert Mails und Benachrichtigungen, erkennt Termine und entwirft Antworten. Unterstützt Hermes, OpenClaw und MCP. Keine Mail wird ohne einen Code gesendet, den nur du bekommst.

→ [Server guide (English)](../SERVER.en.md)

---

Datenschutz: Nichts wird an den Entwickler gesendet. Benachrichtigungen gehen nur dorthin, wo du willst. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Wenn es dir geholfen hat, spendier mir einen Kaffee. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>Unterstützung ist freiwillig – kein Kauf und kein Abo.</sub>

Vollständige Doku: [English](../../README.md#english) · [한국어](../../README.md)
