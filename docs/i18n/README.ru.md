[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Ваши уведомления — куда захотите.*

**Бесплатное приложение с открытым кодом**: пересылает уведомления KakaoTalk, SMS и мессенджеров в Telegram, на webhook или ваш сервер. Без рекламы и ограничений.

**[⬇ Скачать приложение для Android (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 минут

1. Установите APK (разрешите «неизвестные источники»)
2. В Telegram: @BotFather → /newbot, скопируйте токен
3. В «01 · Куда» вставьте токен → напишите боту → «Найти chat ID»
4. В «02» выберите приложения; в «03» разрешите доступ к уведомлениям и отключите оптимизацию батареи
5. В «04» отправьте тест → пришло в Telegram — готово

> Если мешает «ограниченная настройка»: Настройки → Приложения → Joy Bridge → ⋮ → Разрешить ограниченные настройки. Встроенное обучение проведёт по шагам.

## iPhone

iOS не даёт читать уведомления других приложений, поэтому **KakaoTalk невозможен**. Автоматизации приложения **Команды** могут пересылать Сообщения (SMS/iMessage) и почту в Telegram.

1. Команды → Автоматизация → + → «Сообщение» (или Почта) → Запускать сразу
2. Действие «Получить содержимое URL»: `https://api.telegram.org/bot<ТОКЕН>/sendMessage`, метод POST, JSON `chat_id` и `text` (Входные данные › Отправитель, Содержимое)
3. ⚠ В команде хранится токен — не делитесь ею

→ [Shortcuts guide (English)](../../apple/README.en.md)

## Сервер ИИ-помощника (по желанию)

Работает на Raspberry Pi, Linux, macOS или Docker: ИИ сортирует письма и уведомления, находит встречи и готовит ответы. Поддерживает Hermes, OpenClaw и MCP. Письмо не уйдёт без кода, который получаете только вы.

→ [Server guide (English)](../SERVER.en.md)

---

Конфиденциальность: разработчику ничего не отправляется. Уведомления идут только туда, куда вы выбрали. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Если помогло — угостите кофе. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>Поддержка добровольная, это не покупка и не подписка.</sub>

Полная документация: [English](../../README.md#english) · [한국어](../../README.md)
