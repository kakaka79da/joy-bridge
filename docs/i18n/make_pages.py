#!/usr/bin/env python3
"""언어별 빠른 시작 페이지 생성 — docs/i18n/README.<lang>.md
사용: python3 docs/i18n/make_pages.py   (저장소 루트에서)
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent
REL = "https://github.com/kakaka79da/joy-bridge/releases/latest"
NAMES = [("ko", "한국어", "../../README.md"), ("en", "English", "../../README.md#english")]

P = {
 "ja": dict(name="日本語", tag="通知を、好きな場所へ。",
  deck="カカオトーク・SMS・メッセンジャーの通知を Telegram・Webhook・自分のサーバーへ転送する**無料オープンソース**アプリ。広告も期間制限もありません。",
  dl="Android アプリをダウンロード (APK)", a="Android — 5分",
  steps=["APK をインストール（「提供元不明のアプリ」を許可）", "Telegram の @BotFather → /newbot でボットを作り、トークンをコピー", "アプリの「01 · 送り先」にトークンを貼り付け → ボットに何か送る →「chat IDを探す」", "「02」で送るアプリを選び、「03」で通知へのアクセスとバッテリー最適化の除外を許可", "「04」でテスト送信 → Telegram に届けば完了"],
  tip="「制限付き設定」でブロックされたら: 設定 → アプリ → Joy Bridge → ⋮ → 制限付き設定を許可。アプリ内のチュートリアルが手順を案内します。",
  i="iPhone", itext="iOS は他のアプリの通知を読めないため**カカオトークは不可**です。標準の**ショートカット**アプリのオートメーションで、メッセージ（SMS/iMessage）とメールを Telegram へ送れます。",
  isteps=["ショートカット → オートメーション → ＋ →「メッセージ」（またはメール）→ すぐに実行", "アクション「URLの内容を取得」: `https://api.telegram.org/bot<トークン>/sendMessage`、方法 POST、JSON `chat_id` と `text`（ショートカットの入力 › 送信者・内容）", "⚠ ショートカットにはトークンが入るので共有しないでください"],
  s="AI アシスタントサーバー（任意）", stext="Raspberry Pi・Linux・macOS・Docker で動くサーバーが、メールと通知を AI で分類し、予定の抽出と返信の下書きを作ります。Hermes・OpenClaw・MCP に対応。メールは本人が確認コードを入力しない限り送信されません。",
  priv="プライバシー: 開発者には何も送られません。通知は自分で選んだ送り先にだけ届きます。",
  sup="役に立ったらコーヒー1杯で応援してください。", disc="支援は任意の応援であり、購入や有料購読ではありません。", full="詳しい説明"),
 "zh-CN": dict(name="简体中文", tag="通知，送到你想要的地方。",
  deck="把 KakaoTalk、短信和聊天软件的通知转发到 Telegram、Webhook 或你自己的服务器的**免费开源**应用。没有广告，没有期限。",
  dl="下载 Android 应用 (APK)", a="Android — 5 分钟",
  steps=["安装 APK（允许“未知来源应用”）", "在 Telegram 的 @BotFather → /newbot 创建机器人并复制令牌", "在应用“01 · 目的地”粘贴令牌 → 给机器人发条消息 → “查找 chat ID”", "在“02”选择要转发的应用，在“03”允许通知使用权并排除电池优化", "在“04”发送测试 → 到达 Telegram 即完成"],
  tip="如果提示“受限设置”: 设置 → 应用 → Joy Bridge → ⋮ → 允许受限设置。应用内教程会一步步引导你。",
  i="iPhone", itext="iOS 不允许读取其他应用的通知，所以**无法转发 KakaoTalk**。可以用系统自带的**快捷指令**自动化，把信息（短信/iMessage）和邮件发到 Telegram。",
  isteps=["快捷指令 → 自动化 → ＋ → “信息”（或邮件）→ 立即运行", "操作“获取 URL 内容”: `https://api.telegram.org/bot<令牌>/sendMessage`，方法 POST，JSON `chat_id` 和 `text`（快捷指令输入 › 发件人、内容）", "⚠ 快捷指令里含有令牌，请勿分享"],
  s="AI 助理服务器（可选）", stext="运行在树莓派、Linux、macOS 或 Docker 上，用 AI 对邮件和通知分类、提取日程并起草回复。支持 Hermes、OpenClaw、MCP。除非你本人输入确认码，否则绝不发送邮件。",
  priv="隐私: 不向开发者发送任何内容。通知只会发到你选择的地方。",
  sup="如果对你有帮助，请我喝杯咖啡吧。", disc="支持是自愿的，不是购买或订阅。", full="完整文档"),
 "zh-TW": dict(name="繁體中文", tag="通知，送到你想要的地方。",
  deck="把 KakaoTalk、簡訊和通訊軟體的通知轉發到 Telegram、Webhook 或你自己的伺服器的**免費開源**應用程式。沒有廣告，沒有期限。",
  dl="下載 Android 應用程式 (APK)", a="Android — 5 分鐘",
  steps=["安裝 APK（允許「不明來源的應用程式」）", "在 Telegram 的 @BotFather → /newbot 建立機器人並複製權杖", "在應用程式「01 · 目的地」貼上權杖 → 傳訊息給機器人 →「尋找 chat ID」", "在「02」選擇要轉發的應用程式，在「03」允許通知存取權並排除電池最佳化", "在「04」傳送測試 → 送達 Telegram 即完成"],
  tip="如果顯示「受限制的設定」: 設定 → 應用程式 → Joy Bridge → ⋮ → 允許受限制的設定。應用程式內的教學會一步步引導你。",
  i="iPhone", itext="iOS 不允許讀取其他應用程式的通知，因此**無法轉發 KakaoTalk**。可以用內建的**捷徑**自動化，把訊息（簡訊/iMessage）和郵件傳到 Telegram。",
  isteps=["捷徑 → 自動化 → ＋ →「訊息」（或郵件）→ 立即執行", "動作「取得 URL 內容」: `https://api.telegram.org/bot<權杖>/sendMessage`，方法 POST，JSON `chat_id` 與 `text`（捷徑輸入 › 寄件人、內容）", "⚠ 捷徑內含權杖，請勿分享"],
  s="AI 助理伺服器（選用）", stext="可在樹莓派、Linux、macOS 或 Docker 執行，用 AI 為郵件和通知分類、擷取行程並草擬回覆。支援 Hermes、OpenClaw、MCP。除非你本人輸入確認碼，否則絕不寄出郵件。",
  priv="隱私: 不會傳送任何內容給開發者。通知只會送到你選擇的地方。",
  sup="如果對你有幫助，請我喝杯咖啡吧。", disc="贊助是自願的，不是購買或訂閱。", full="完整文件"),
 "es": dict(name="Español", tag="Tus notificaciones, donde tú quieras.",
  deck="App **gratuita y de código abierto** que reenvía notificaciones de KakaoTalk, SMS y mensajería a Telegram, un webhook o tu propio servidor. Sin anuncios ni límites de tiempo.",
  dl="Descargar la app Android (APK)", a="Android — 5 minutos",
  steps=["Instala el APK (permite «apps de origen desconocido»)", "En Telegram, @BotFather → /newbot y copia el token", "En «01 · Destino» pega el token → escribe a tu bot → «Buscar chat ID»", "En «02» elige las apps; en «03» permite el acceso a notificaciones y excluye la app de la optimización de batería", "En «04» envía una prueba → si llega a Telegram, listo"],
  tip="Si aparece «ajuste restringido»: Ajustes → Aplicaciones → Joy Bridge → ⋮ → Permitir ajustes restringidos. El tutorial de la app te guía paso a paso.",
  i="iPhone", itext="iOS no deja leer notificaciones de otras apps, así que **KakaoTalk no es posible**. Con las automatizaciones de la app **Atajos** puedes enviar Mensajes (SMS/iMessage) y correo a Telegram.",
  isteps=["Atajos → Automatización → + → «Mensaje» (o Correo) → Ejecutar inmediatamente", "Acción «Obtener contenido de URL»: `https://api.telegram.org/bot<TOKEN>/sendMessage`, método POST, JSON `chat_id` y `text` (Entrada del atajo › Remitente, Contenido)", "⚠ El atajo contiene tu token: no lo compartas"],
  s="Servidor asistente IA (opcional)", stext="Funciona en Raspberry Pi, Linux, macOS o Docker: la IA clasifica correos y notificaciones, extrae citas y redacta respuestas. Compatible con Hermes, OpenClaw y MCP. Nunca envía un correo sin un código que solo tú recibes.",
  priv="Privacidad: no se envía nada al desarrollador. Las notificaciones solo van a donde tú elijas.",
  sup="Si te ha ayudado, invítame a un café.", disc="El apoyo es voluntario; no es una compra ni una suscripción.", full="Documentación completa"),
 "fr": dict(name="Français", tag="Vos notifications, là où vous voulez.",
  deck="Appli **gratuite et open source** qui transfère les notifications de KakaoTalk, des SMS et des messageries vers Telegram, un webhook ou votre propre serveur. Sans pub, sans limite de durée.",
  dl="Télécharger l’appli Android (APK)", a="Android — 5 minutes",
  steps=["Installez l’APK (autorisez les « sources inconnues »)", "Dans Telegram, @BotFather → /newbot et copiez le jeton", "Dans « 01 · Destination », collez le jeton → écrivez au bot → « Trouver le chat ID »", "En « 02 » choisissez les applis ; en « 03 » autorisez l’accès aux notifications et excluez l’appli de l’optimisation de la batterie", "En « 04 » envoyez un test → s’il arrive dans Telegram, c’est fini"],
  tip="Si « paramètre restreint » bloque : Paramètres → Applis → Joy Bridge → ⋮ → Autoriser les paramètres restreints. Le tutoriel intégré vous guide pas à pas.",
  i="iPhone", itext="iOS n’autorise pas la lecture des notifications d’autres applis : **KakaoTalk est impossible**. Les automatisations de l’appli **Raccourcis** peuvent envoyer Messages (SMS/iMessage) et e-mails vers Telegram.",
  isteps=["Raccourcis → Automatisation → + → « Message » (ou E-mail) → Exécuter immédiatement", "Action « Obtenir le contenu de l’URL » : `https://api.telegram.org/bot<JETON>/sendMessage`, méthode POST, JSON `chat_id` et `text` (Entrée du raccourci › Expéditeur, Contenu)", "⚠ Le raccourci contient votre jeton : ne le partagez pas"],
  s="Serveur assistant IA (facultatif)", stext="Tourne sur Raspberry Pi, Linux, macOS ou Docker : l’IA trie e-mails et notifications, extrait les rendez-vous et rédige des réponses. Compatible Hermes, OpenClaw et MCP. Aucun e-mail n’est envoyé sans un code que vous seul recevez.",
  priv="Confidentialité : rien n’est envoyé au développeur. Les notifications ne vont que là où vous le décidez.",
  sup="Si cela vous a aidé, offrez-moi un café.", disc="Le soutien est volontaire ; ce n’est ni un achat ni un abonnement.", full="Documentation complète"),
 "de": dict(name="Deutsch", tag="Deine Benachrichtigungen, wohin du willst.",
  deck="**Kostenlose Open-Source**-App, die Benachrichtigungen von KakaoTalk, SMS und Messengern an Telegram, einen Webhook oder deinen eigenen Server weiterleitet. Ohne Werbung, ohne Zeitlimit.",
  dl="Android-App herunterladen (APK)", a="Android — 5 Minuten",
  steps=["APK installieren („Unbekannte Apps“ erlauben)", "In Telegram @BotFather → /newbot, Token kopieren", "In „01 · Ziel“ Token einfügen → dem Bot schreiben → „Chat-ID finden“", "In „02“ Apps wählen; in „03“ Benachrichtigungszugriff erlauben und Akku-Optimierung ausschalten", "In „04“ Test senden → kommt er in Telegram an, bist du fertig"],
  tip="Bei „eingeschränkter Einstellung“: Einstellungen → Apps → Joy Bridge → ⋮ → Eingeschränkte Einstellungen zulassen. Die Anleitung in der App führt Schritt für Schritt.",
  i="iPhone", itext="iOS erlaubt kein Lesen fremder Benachrichtigungen – **KakaoTalk geht nicht**. Mit Automationen der App **Kurzbefehle** lassen sich Nachrichten (SMS/iMessage) und Mails an Telegram senden.",
  isteps=["Kurzbefehle → Automation → + → „Nachricht“ (oder E-Mail) → Sofort ausführen", "Aktion „Inhalte von URL abrufen“: `https://api.telegram.org/bot<TOKEN>/sendMessage`, Methode POST, JSON `chat_id` und `text` (Kurzbefehleingabe › Absender, Inhalt)", "⚠ Der Kurzbefehl enthält deinen Token – nicht teilen"],
  s="KI-Assistent-Server (optional)", stext="Läuft auf Raspberry Pi, Linux, macOS oder Docker: Die KI sortiert Mails und Benachrichtigungen, erkennt Termine und entwirft Antworten. Unterstützt Hermes, OpenClaw und MCP. Keine Mail wird ohne einen Code gesendet, den nur du bekommst.",
  priv="Datenschutz: Nichts wird an den Entwickler gesendet. Benachrichtigungen gehen nur dorthin, wo du willst.",
  sup="Wenn es dir geholfen hat, spendier mir einen Kaffee.", disc="Unterstützung ist freiwillig – kein Kauf und kein Abo.", full="Vollständige Doku"),
 "pt-BR": dict(name="Português", tag="Suas notificações, onde você quiser.",
  deck="App **gratuito e de código aberto** que encaminha notificações do KakaoTalk, SMS e mensageiros para o Telegram, um webhook ou seu próprio servidor. Sem anúncios, sem limite de tempo.",
  dl="Baixar o app Android (APK)", a="Android — 5 minutos",
  steps=["Instale o APK (permita “apps de fontes desconhecidas”)", "No Telegram, @BotFather → /newbot e copie o token", "Em “01 · Destino” cole o token → mande algo ao bot → “Encontrar chat ID”", "Em “02” escolha os apps; em “03” permita o acesso às notificações e remova da otimização de bateria", "Em “04” envie um teste → chegou no Telegram, pronto"],
  tip="Se aparecer “configuração restrita”: Configurações → Apps → Joy Bridge → ⋮ → Permitir configurações restritas. O tutorial do app guia passo a passo.",
  i="iPhone", itext="O iOS não permite ler notificações de outros apps, então **o KakaoTalk não é possível**. Com as automações do app **Atalhos** dá para enviar Mensagens (SMS/iMessage) e e-mails ao Telegram.",
  isteps=["Atalhos → Automação → + → “Mensagem” (ou E-mail) → Executar Imediatamente", "Ação “Obter Conteúdo de URL”: `https://api.telegram.org/bot<TOKEN>/sendMessage`, método POST, JSON `chat_id` e `text` (Entrada do Atalho › Remetente, Conteúdo)", "⚠ O atalho contém seu token: não compartilhe"],
  s="Servidor assistente de IA (opcional)", stext="Roda em Raspberry Pi, Linux, macOS ou Docker: a IA classifica e-mails e notificações, extrai compromissos e rascunha respostas. Compatível com Hermes, OpenClaw e MCP. Nenhum e-mail é enviado sem um código que só você recebe.",
  priv="Privacidade: nada é enviado ao desenvolvedor. As notificações vão só para onde você escolher.",
  sup="Se isto ajudou, me pague um café.", disc="O apoio é voluntário; não é compra nem assinatura.", full="Documentação completa"),
 "ru": dict(name="Русский", tag="Ваши уведомления — куда захотите.",
  deck="**Бесплатное приложение с открытым кодом**: пересылает уведомления KakaoTalk, SMS и мессенджеров в Telegram, на webhook или ваш сервер. Без рекламы и ограничений.",
  dl="Скачать приложение для Android (APK)", a="Android — 5 минут",
  steps=["Установите APK (разрешите «неизвестные источники»)", "В Telegram: @BotFather → /newbot, скопируйте токен", "В «01 · Куда» вставьте токен → напишите боту → «Найти chat ID»", "В «02» выберите приложения; в «03» разрешите доступ к уведомлениям и отключите оптимизацию батареи", "В «04» отправьте тест → пришло в Telegram — готово"],
  tip="Если мешает «ограниченная настройка»: Настройки → Приложения → Joy Bridge → ⋮ → Разрешить ограниченные настройки. Встроенное обучение проведёт по шагам.",
  i="iPhone", itext="iOS не даёт читать уведомления других приложений, поэтому **KakaoTalk невозможен**. Автоматизации приложения **Команды** могут пересылать Сообщения (SMS/iMessage) и почту в Telegram.",
  isteps=["Команды → Автоматизация → + → «Сообщение» (или Почта) → Запускать сразу", "Действие «Получить содержимое URL»: `https://api.telegram.org/bot<ТОКЕН>/sendMessage`, метод POST, JSON `chat_id` и `text` (Входные данные › Отправитель, Содержимое)", "⚠ В команде хранится токен — не делитесь ею"],
  s="Сервер ИИ-помощника (по желанию)", stext="Работает на Raspberry Pi, Linux, macOS или Docker: ИИ сортирует письма и уведомления, находит встречи и готовит ответы. Поддерживает Hermes, OpenClaw и MCP. Письмо не уйдёт без кода, который получаете только вы.",
  priv="Конфиденциальность: разработчику ничего не отправляется. Уведомления идут только туда, куда вы выбрали.",
  sup="Если помогло — угостите кофе.", disc="Поддержка добровольная, это не покупка и не подписка.", full="Полная документация"),
 "ar": dict(name="العربية", rtl=True, tag="إشعاراتك، إلى حيث تريد.",
  deck="تطبيق **مجاني ومفتوح المصدر** يحوّل إشعارات KakaoTalk والرسائل القصيرة وتطبيقات المراسلة إلى Telegram أو Webhook أو خادمك الخاص. بلا إعلانات وبلا حدود زمنية.",
  dl="تنزيل تطبيق Android ‏(APK)", a="Android — خمس دقائق",
  steps=["ثبّت ملف APK (اسمح بالتطبيقات من مصادر غير معروفة)", "في Telegram افتح ‎@BotFather ثم ‎/newbot وانسخ الرمز", "في «01 · الوجهة» الصق الرمز ← راسل البوت ← «البحث عن chat ID»", "في «02» اختر التطبيقات، وفي «03» اسمح بالوصول إلى الإشعارات واستثنِ التطبيق من تحسين البطارية", "في «04» أرسل اختبارًا ← إن وصل إلى Telegram فقد انتهيت"],
  tip="إذا ظهر «إعداد مقيّد»: الإعدادات ← التطبيقات ← Joy Bridge ← ⋮ ← السماح بالإعدادات المقيّدة. الدليل داخل التطبيق يرشدك خطوة بخطوة.",
  i="iPhone", itext="لا يسمح iOS بقراءة إشعارات التطبيقات الأخرى، لذا **لا يمكن تحويل KakaoTalk**. يمكنك عبر أتمتة تطبيق **الاختصارات** إرسال الرسائل (SMS/iMessage) والبريد إلى Telegram.",
  isteps=["الاختصارات ← الأتمتة ← + ← «رسالة» (أو بريد) ← التشغيل فورًا", "إجراء «الحصول على محتويات URL»: `https://api.telegram.org/bot<TOKEN>/sendMessage` بطريقة POST ومحتوى JSON فيه `chat_id` و`text` (مدخلات الاختصار ← المرسل، المحتوى)", "⚠ يحتوي الاختصار على الرمز، فلا تشاركه"],
  s="خادم المساعد الذكي (اختياري)", stext="يعمل على Raspberry Pi أو Linux أو macOS أو Docker: يصنّف الذكاء الاصطناعي البريد والإشعارات ويستخرج المواعيد ويكتب مسودات الردود. يدعم Hermes وOpenClaw وMCP. لا يُرسل أي بريد دون رمز تستلمه أنت وحدك.",
  priv="الخصوصية: لا يُرسل أي شيء إلى المطوّر. تذهب الإشعارات فقط إلى حيث تختار.",
  sup="إن كان مفيدًا لك فادعمني بفنجان قهوة.", disc="الدعم تطوعي وليس شراءً ولا اشتراكًا.", full="التوثيق الكامل"),
 "he": dict(name="עברית", rtl=True, tag="ההתראות שלך, לאן שתרצה.",
  deck="אפליקציה **חינמית בקוד פתוח** שמעבירה התראות מ-KakaoTalk, מ-SMS ומאפליקציות מסרים ל-Telegram, ל-Webhook או לשרת שלך. בלי פרסומות ובלי הגבלת זמן.",
  dl="הורדת אפליקציית Android ‏(APK)", a="Android — חמש דקות",
  steps=["התקן את ה-APK (אפשר «אפליקציות ממקורות לא ידועים»)", "ב-Telegram פתח ‎@BotFather ← ‎/newbot והעתק את האסימון", "ב«01 · יעד» הדבק את האסימון ← שלח הודעה לבוט ← «מצא chat ID»", "ב«02» בחר אפליקציות; ב«03» אפשר גישה להתראות והוצא מאופטימיזציית סוללה", "ב«04» שלח בדיקה ← אם הגיעה ל-Telegram, סיימת"],
  tip="אם נחסם כ«הגדרה מוגבלת»: הגדרות ← אפליקציות ← Joy Bridge ← ⋮ ← אפשר הגדרות מוגבלות. המדריך באפליקציה ילווה אותך צעד אחר צעד.",
  i="iPhone", itext="iOS לא מאפשר לקרוא התראות של אפליקציות אחרות, ולכן **אי אפשר להעביר KakaoTalk**. עם אוטומציות באפליקציית **קיצורים** אפשר לשלוח הודעות (SMS/iMessage) ומיילים ל-Telegram.",
  isteps=["קיצורים ← אוטומציה ← + ← «הודעה» (או דוא״ל) ← הרץ מיד", "פעולה «קבל תוכן של URL»: `https://api.telegram.org/bot<TOKEN>/sendMessage`, שיטה POST, ‏JSON עם `chat_id` ו-`text` (קלט הקיצור ← שולח, תוכן)", "⚠ הקיצור מכיל את האסימון — אל תשתף אותו"],
  s="שרת עוזר AI (רשות)", stext="רץ על Raspberry Pi, ‏Linux, ‏macOS או Docker: ה-AI ממיין מיילים והתראות, מזהה פגישות ומנסח תשובות. תומך ב-Hermes, ‏OpenClaw ו-MCP. שום מייל לא נשלח בלי קוד שרק אתה מקבל.",
  priv="פרטיות: שום דבר לא נשלח למפתח. ההתראות הולכות רק לאן שבחרת.",
  sup="אם זה עזר לך, קנה לי קפה.", disc="התמיכה התנדבותית ואינה רכישה או מנוי.", full="תיעוד מלא"),
 "vi": dict(name="Tiếng Việt", tag="Thông báo của bạn, đến nơi bạn muốn.",
  deck="Ứng dụng **miễn phí, mã nguồn mở** chuyển thông báo KakaoTalk, SMS và ứng dụng nhắn tin sang Telegram, webhook hoặc máy chủ của bạn. Không quảng cáo, không giới hạn thời gian.",
  dl="Tải ứng dụng Android (APK)", a="Android — 5 phút",
  steps=["Cài APK (cho phép “ứng dụng không rõ nguồn gốc”)", "Trong Telegram, @BotFather → /newbot rồi sao chép token", "Ở “01 · Nơi nhận” dán token → nhắn cho bot → “Tìm chat ID”", "Ở “02” chọn ứng dụng; ở “03” cho phép truy cập thông báo và loại khỏi tối ưu hóa pin", "Ở “04” gửi thử → đến Telegram là xong"],
  tip="Nếu bị chặn là “cài đặt bị hạn chế”: Cài đặt → Ứng dụng → Joy Bridge → ⋮ → Cho phép cài đặt bị hạn chế. Hướng dẫn trong ứng dụng sẽ dẫn bạn từng bước.",
  i="iPhone", itext="iOS không cho đọc thông báo của ứng dụng khác nên **không thể chuyển KakaoTalk**. Có thể dùng tự động hóa của ứng dụng **Phím tắt** để gửi Tin nhắn (SMS/iMessage) và email sang Telegram.",
  isteps=["Phím tắt → Tự động hóa → + → “Tin nhắn” (hoặc Email) → Chạy ngay lập tức", "Tác vụ “Nhận nội dung của URL”: `https://api.telegram.org/bot<TOKEN>/sendMessage`, phương thức POST, JSON `chat_id` và `text` (Đầu vào phím tắt › Người gửi, Nội dung)", "⚠ Phím tắt chứa token — đừng chia sẻ"],
  s="Máy chủ trợ lý AI (tùy chọn)", stext="Chạy trên Raspberry Pi, Linux, macOS hoặc Docker: AI phân loại email và thông báo, trích lịch hẹn và soạn nháp trả lời. Hỗ trợ Hermes, OpenClaw và MCP. Không bao giờ gửi email nếu không có mã chỉ bạn nhận được.",
  priv="Quyền riêng tư: không gửi gì cho nhà phát triển. Thông báo chỉ đến nơi bạn chọn.",
  sup="Nếu thấy hữu ích, hãy mời tôi một ly cà phê.", disc="Ủng hộ là tự nguyện, không phải mua hàng hay đăng ký.", full="Tài liệu đầy đủ"),
 "id": dict(name="Bahasa Indonesia", tag="Notifikasi Anda, ke mana pun Anda mau.",
  deck="Aplikasi **gratis dan sumber terbuka** yang meneruskan notifikasi KakaoTalk, SMS, dan aplikasi pesan ke Telegram, webhook, atau server Anda sendiri. Tanpa iklan, tanpa batas waktu.",
  dl="Unduh aplikasi Android (APK)", a="Android — 5 menit",
  steps=["Pasang APK (izinkan “aplikasi tak dikenal”)", "Di Telegram, @BotFather → /newbot lalu salin token", "Di “01 · Tujuan” tempel token → kirim pesan ke bot → “Cari chat ID”", "Di “02” pilih aplikasi; di “03” izinkan akses notifikasi dan kecualikan dari pengoptimalan baterai", "Di “04” kirim uji → sampai di Telegram berarti selesai"],
  tip="Jika diblokir sebagai “setelan terbatas”: Setelan → Aplikasi → Joy Bridge → ⋮ → Izinkan setelan terbatas. Tutorial di aplikasi memandu langkah demi langkah.",
  i="iPhone", itext="iOS tidak mengizinkan membaca notifikasi aplikasi lain, jadi **KakaoTalk tidak bisa**. Otomatisasi di aplikasi **Pintasan** dapat mengirim Pesan (SMS/iMessage) dan email ke Telegram.",
  isteps=["Pintasan → Otomatisasi → + → “Pesan” (atau Email) → Jalankan Segera", "Tindakan “Dapatkan Konten URL”: `https://api.telegram.org/bot<TOKEN>/sendMessage`, metode POST, JSON `chat_id` dan `text` (Input Pintasan › Pengirim, Konten)", "⚠ Pintasan berisi token Anda — jangan dibagikan"],
  s="Server asisten AI (opsional)", stext="Berjalan di Raspberry Pi, Linux, macOS, atau Docker: AI memilah email dan notifikasi, mengambil jadwal, dan membuat draf balasan. Mendukung Hermes, OpenClaw, dan MCP. Email tidak pernah terkirim tanpa kode yang hanya Anda terima.",
  priv="Privasi: tidak ada yang dikirim ke pengembang. Notifikasi hanya ke tempat yang Anda pilih.",
  sup="Jika ini membantu, traktir saya kopi.", disc="Dukungan bersifat sukarela, bukan pembelian atau langganan.", full="Dokumentasi lengkap"),
}

def bar(prefix: str) -> str:
    items = [f"[{n}]({prefix}{u})" for _, n, u in NAMES] + [f"[{d['name']}](README.{k}.md)" for k, d in P.items()]
    return " · ".join(items)

for k, d in P.items():
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(d["steps"], 1))
    isteps = "\n".join(f"{i}. {s}" for i, s in enumerate(d["isteps"], 1))
    body = f"""<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*{d['tag']}*

{d['deck']}

**[⬇ {d['dl']}]({REL})**

## {d['a']}

{steps}

> {d['tip']}

## {d['i']}

{d['itext']}

{isteps}

→ [Shortcuts guide (English)](../../apple/README.en.md)

## {d['s']}

{d['stext']}

→ [Server guide (English)](../SERVER.en.md)

---

{d['priv']} · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

{d['sup']} [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>{d['disc']}</sub>

{d['full']}: [English](../../README.md#english) · [한국어](../../README.md)
"""
    if d.get("rtl"):
        body = f'<div dir="rtl">\n\n{body}\n</div>\n'
    (OUT / f"README.{k}.md").write_text(bar("") + "\n\n---\n\n" + body, encoding="utf-8")
    print("  ✔", k)

# 루트 README 용 언어 바
root = " · ".join(["**한국어**", "[English](#english)"] + [f"[{d['name']}](docs/i18n/README.{k}.md)" for k, d in P.items()])
(OUT / "LANGBAR.txt").write_text(root + "\n", encoding="utf-8")
