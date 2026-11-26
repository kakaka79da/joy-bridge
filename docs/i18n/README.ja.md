[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*通知を、好きな場所へ。*

カカオトーク・SMS・メッセンジャーの通知を Telegram・Webhook・自分のサーバーへ転送する**無料オープンソース**アプリ。広告も期間制限もありません。

**[⬇ Android アプリをダウンロード (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5分

1. APK をインストール（「提供元不明のアプリ」を許可）
2. Telegram の @BotFather → /newbot でボットを作り、トークンをコピー
3. アプリの「01 · 送り先」にトークンを貼り付け → ボットに何か送る →「chat IDを探す」
4. 「02」で送るアプリを選び、「03」で通知へのアクセスとバッテリー最適化の除外を許可
5. 「04」でテスト送信 → Telegram に届けば完了

> 「制限付き設定」でブロックされたら: 設定 → アプリ → Joy Bridge → ⋮ → 制限付き設定を許可。アプリ内のチュートリアルが手順を案内します。

## iPhone

iOS は他のアプリの通知を読めないため**カカオトークは不可**です。標準の**ショートカット**アプリのオートメーションで、メッセージ（SMS/iMessage）とメールを Telegram へ送れます。

1. ショートカット → オートメーション → ＋ →「メッセージ」（またはメール）→ すぐに実行
2. アクション「URLの内容を取得」: `https://api.telegram.org/bot<トークン>/sendMessage`、方法 POST、JSON `chat_id` と `text`（ショートカットの入力 › 送信者・内容）
3. ⚠ ショートカットにはトークンが入るので共有しないでください

→ [Shortcuts guide (English)](../../apple/README.en.md)

## AI アシスタントサーバー（任意）

Raspberry Pi・Linux・macOS・Docker で動くサーバーが、メールと通知を AI で分類し、予定の抽出と返信の下書きを作ります。Hermes・OpenClaw・MCP に対応。メールは本人が確認コードを入力しない限り送信されません。

→ [Server guide (English)](../SERVER.en.md)

---

プライバシー: 開発者には何も送られません。通知は自分で選んだ送り先にだけ届きます。 · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

役に立ったらコーヒー1杯で応援してください。 [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>支援は任意の応援であり、購入や有料購読ではありません。</sub>

詳しい説明: [English](../../README.md#english) · [한국어](../../README.md)
