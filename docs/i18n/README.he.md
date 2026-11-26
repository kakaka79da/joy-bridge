[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<div dir="rtl">

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*ההתראות שלך, לאן שתרצה.*

אפליקציה **חינמית בקוד פתוח** שמעבירה התראות מ-KakaoTalk, מ-SMS ומאפליקציות מסרים ל-Telegram, ל-Webhook או לשרת שלך. בלי פרסומות ובלי הגבלת זמן.

**[⬇ הורדת אפליקציית Android ‏(APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — חמש דקות

1. התקן את ה-APK (אפשר «אפליקציות ממקורות לא ידועים»)
2. ב-Telegram פתח ‎@BotFather ← ‎/newbot והעתק את האסימון
3. ב«01 · יעד» הדבק את האסימון ← שלח הודעה לבוט ← «מצא chat ID»
4. ב«02» בחר אפליקציות; ב«03» אפשר גישה להתראות והוצא מאופטימיזציית סוללה
5. ב«04» שלח בדיקה ← אם הגיעה ל-Telegram, סיימת

> אם נחסם כ«הגדרה מוגבלת»: הגדרות ← אפליקציות ← Joy Bridge ← ⋮ ← אפשר הגדרות מוגבלות. המדריך באפליקציה ילווה אותך צעד אחר צעד.

## iPhone

iOS לא מאפשר לקרוא התראות של אפליקציות אחרות, ולכן **אי אפשר להעביר KakaoTalk**. עם אוטומציות באפליקציית **קיצורים** אפשר לשלוח הודעות (SMS/iMessage) ומיילים ל-Telegram.

1. קיצורים ← אוטומציה ← + ← «הודעה» (או דוא״ל) ← הרץ מיד
2. פעולה «קבל תוכן של URL»: `https://api.telegram.org/bot<TOKEN>/sendMessage`, שיטה POST, ‏JSON עם `chat_id` ו-`text` (קלט הקיצור ← שולח, תוכן)
3. ⚠ הקיצור מכיל את האסימון — אל תשתף אותו

→ [Shortcuts guide (English)](../../apple/README.en.md)

## שרת עוזר AI (רשות)

רץ על Raspberry Pi, ‏Linux, ‏macOS או Docker: ה-AI ממיין מיילים והתראות, מזהה פגישות ומנסח תשובות. תומך ב-Hermes, ‏OpenClaw ו-MCP. שום מייל לא נשלח בלי קוד שרק אתה מקבל.

→ [Server guide (English)](../SERVER.en.md)

---

פרטיות: שום דבר לא נשלח למפתח. ההתראות הולכות רק לאן שבחרת. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

אם זה עזר לך, קנה לי קפה. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>התמיכה התנדבותית ואינה רכישה או מנוי.</sub>

תיעוד מלא: [English](../../README.md#english) · [한국어](../../README.md)

</div>
