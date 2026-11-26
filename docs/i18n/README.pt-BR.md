[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Suas notificações, onde você quiser.*

App **gratuito e de código aberto** que encaminha notificações do KakaoTalk, SMS e mensageiros para o Telegram, um webhook ou seu próprio servidor. Sem anúncios, sem limite de tempo.

**[⬇ Baixar o app Android (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 minutos

1. Instale o APK (permita “apps de fontes desconhecidas”)
2. No Telegram, @BotFather → /newbot e copie o token
3. Em “01 · Destino” cole o token → mande algo ao bot → “Encontrar chat ID”
4. Em “02” escolha os apps; em “03” permita o acesso às notificações e remova da otimização de bateria
5. Em “04” envie um teste → chegou no Telegram, pronto

> Se aparecer “configuração restrita”: Configurações → Apps → Joy Bridge → ⋮ → Permitir configurações restritas. O tutorial do app guia passo a passo.

## iPhone

O iOS não permite ler notificações de outros apps, então **o KakaoTalk não é possível**. Com as automações do app **Atalhos** dá para enviar Mensagens (SMS/iMessage) e e-mails ao Telegram.

1. Atalhos → Automação → + → “Mensagem” (ou E-mail) → Executar Imediatamente
2. Ação “Obter Conteúdo de URL”: `https://api.telegram.org/bot<TOKEN>/sendMessage`, método POST, JSON `chat_id` e `text` (Entrada do Atalho › Remetente, Conteúdo)
3. ⚠ O atalho contém seu token: não compartilhe

→ [Shortcuts guide (English)](../../apple/README.en.md)

## Servidor assistente de IA (opcional)

Roda em Raspberry Pi, Linux, macOS ou Docker: a IA classifica e-mails e notificações, extrai compromissos e rascunha respostas. Compatível com Hermes, OpenClaw e MCP. Nenhum e-mail é enviado sem um código que só você recebe.

→ [Server guide (English)](../SERVER.en.md)

---

Privacidade: nada é enviado ao desenvolvedor. As notificações vão só para onde você escolher. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Se isto ajudou, me pague um café. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>O apoio é voluntário; não é compra nem assinatura.</sub>

Documentação completa: [English](../../README.md#english) · [한국어](../../README.md)
