[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Tus notificaciones, donde tú quieras.*

App **gratuita y de código abierto** que reenvía notificaciones de KakaoTalk, SMS y mensajería a Telegram, un webhook o tu propio servidor. Sin anuncios ni límites de tiempo.

**[⬇ Descargar la app Android (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 minutos

1. Instala el APK (permite «apps de origen desconocido»)
2. En Telegram, @BotFather → /newbot y copia el token
3. En «01 · Destino» pega el token → escribe a tu bot → «Buscar chat ID»
4. En «02» elige las apps; en «03» permite el acceso a notificaciones y excluye la app de la optimización de batería
5. En «04» envía una prueba → si llega a Telegram, listo

> Si aparece «ajuste restringido»: Ajustes → Aplicaciones → Joy Bridge → ⋮ → Permitir ajustes restringidos. El tutorial de la app te guía paso a paso.

## iPhone

iOS no deja leer notificaciones de otras apps, así que **KakaoTalk no es posible**. Con las automatizaciones de la app **Atajos** puedes enviar Mensajes (SMS/iMessage) y correo a Telegram.

1. Atajos → Automatización → + → «Mensaje» (o Correo) → Ejecutar inmediatamente
2. Acción «Obtener contenido de URL»: `https://api.telegram.org/bot<TOKEN>/sendMessage`, método POST, JSON `chat_id` y `text` (Entrada del atajo › Remitente, Contenido)
3. ⚠ El atajo contiene tu token: no lo compartas

→ [Shortcuts guide (English)](../../apple/README.en.md)

## Servidor asistente IA (opcional)

Funciona en Raspberry Pi, Linux, macOS o Docker: la IA clasifica correos y notificaciones, extrae citas y redacta respuestas. Compatible con Hermes, OpenClaw y MCP. Nunca envía un correo sin un código que solo tú recibes.

→ [Server guide (English)](../SERVER.en.md)

---

Privacidad: no se envía nada al desarrollador. Las notificaciones solo van a donde tú elijas. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Si te ha ayudado, invítame a un café. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>El apoyo es voluntario; no es una compra ni una suscripción.</sub>

Documentación completa: [English](../../README.md#english) · [한국어](../../README.md)
