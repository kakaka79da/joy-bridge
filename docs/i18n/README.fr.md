[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Vos notifications, là où vous voulez.*

Appli **gratuite et open source** qui transfère les notifications de KakaoTalk, des SMS et des messageries vers Telegram, un webhook ou votre propre serveur. Sans pub, sans limite de durée.

**[⬇ Télécharger l’appli Android (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 minutes

1. Installez l’APK (autorisez les « sources inconnues »)
2. Dans Telegram, @BotFather → /newbot et copiez le jeton
3. Dans « 01 · Destination », collez le jeton → écrivez au bot → « Trouver le chat ID »
4. En « 02 » choisissez les applis ; en « 03 » autorisez l’accès aux notifications et excluez l’appli de l’optimisation de la batterie
5. En « 04 » envoyez un test → s’il arrive dans Telegram, c’est fini

> Si « paramètre restreint » bloque : Paramètres → Applis → Joy Bridge → ⋮ → Autoriser les paramètres restreints. Le tutoriel intégré vous guide pas à pas.

## iPhone

iOS n’autorise pas la lecture des notifications d’autres applis : **KakaoTalk est impossible**. Les automatisations de l’appli **Raccourcis** peuvent envoyer Messages (SMS/iMessage) et e-mails vers Telegram.

1. Raccourcis → Automatisation → + → « Message » (ou E-mail) → Exécuter immédiatement
2. Action « Obtenir le contenu de l’URL » : `https://api.telegram.org/bot<JETON>/sendMessage`, méthode POST, JSON `chat_id` et `text` (Entrée du raccourci › Expéditeur, Contenu)
3. ⚠ Le raccourci contient votre jeton : ne le partagez pas

→ [Shortcuts guide (English)](../../apple/README.en.md)

## Serveur assistant IA (facultatif)

Tourne sur Raspberry Pi, Linux, macOS ou Docker : l’IA trie e-mails et notifications, extrait les rendez-vous et rédige des réponses. Compatible Hermes, OpenClaw et MCP. Aucun e-mail n’est envoyé sans un code que vous seul recevez.

→ [Server guide (English)](../SERVER.en.md)

---

Confidentialité : rien n’est envoyé au développeur. Les notifications ne vont que là où vous le décidez. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Si cela vous a aidé, offrez-moi un café. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>Le soutien est volontaire ; ce n’est ni un achat ni un abonnement.</sub>

Documentation complète: [English](../../README.md#english) · [한국어](../../README.md)
