[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<div dir="rtl">

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*إشعاراتك، إلى حيث تريد.*

تطبيق **مجاني ومفتوح المصدر** يحوّل إشعارات KakaoTalk والرسائل القصيرة وتطبيقات المراسلة إلى Telegram أو Webhook أو خادمك الخاص. بلا إعلانات وبلا حدود زمنية.

**[⬇ تنزيل تطبيق Android ‏(APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — خمس دقائق

1. ثبّت ملف APK (اسمح بالتطبيقات من مصادر غير معروفة)
2. في Telegram افتح ‎@BotFather ثم ‎/newbot وانسخ الرمز
3. في «01 · الوجهة» الصق الرمز ← راسل البوت ← «البحث عن chat ID»
4. في «02» اختر التطبيقات، وفي «03» اسمح بالوصول إلى الإشعارات واستثنِ التطبيق من تحسين البطارية
5. في «04» أرسل اختبارًا ← إن وصل إلى Telegram فقد انتهيت

> إذا ظهر «إعداد مقيّد»: الإعدادات ← التطبيقات ← Joy Bridge ← ⋮ ← السماح بالإعدادات المقيّدة. الدليل داخل التطبيق يرشدك خطوة بخطوة.

## iPhone

لا يسمح iOS بقراءة إشعارات التطبيقات الأخرى، لذا **لا يمكن تحويل KakaoTalk**. يمكنك عبر أتمتة تطبيق **الاختصارات** إرسال الرسائل (SMS/iMessage) والبريد إلى Telegram.

1. الاختصارات ← الأتمتة ← + ← «رسالة» (أو بريد) ← التشغيل فورًا
2. إجراء «الحصول على محتويات URL»: `https://api.telegram.org/bot<TOKEN>/sendMessage` بطريقة POST ومحتوى JSON فيه `chat_id` و`text` (مدخلات الاختصار ← المرسل، المحتوى)
3. ⚠ يحتوي الاختصار على الرمز، فلا تشاركه

→ [Shortcuts guide (English)](../../apple/README.en.md)

## خادم المساعد الذكي (اختياري)

يعمل على Raspberry Pi أو Linux أو macOS أو Docker: يصنّف الذكاء الاصطناعي البريد والإشعارات ويستخرج المواعيد ويكتب مسودات الردود. يدعم Hermes وOpenClaw وMCP. لا يُرسل أي بريد دون رمز تستلمه أنت وحدك.

→ [Server guide (English)](../SERVER.en.md)

---

الخصوصية: لا يُرسل أي شيء إلى المطوّر. تذهب الإشعارات فقط إلى حيث تختار. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

إن كان مفيدًا لك فادعمني بفنجان قهوة. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>الدعم تطوعي وليس شراءً ولا اشتراكًا.</sub>

التوثيق الكامل: [English](../../README.md#english) · [한국어](../../README.md)

</div>
