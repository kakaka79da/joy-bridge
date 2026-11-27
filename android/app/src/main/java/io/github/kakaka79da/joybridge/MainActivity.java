package io.github.kakaka79da.joybridge;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.text.InputType;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Joy Bridge 설정 화면 — 잡지 지면처럼 위에서 아래로 읽히는 한 페이지. */
public class MainActivity extends Activity {

    static final String REPO = "https://github.com/kakaka79da/joy-bridge";

    private Ui ui;
    private TextView status, appsLine;
    private Switch master, tgOn, whOn, srvOn, quietOn, srvReply;
    private LinearLayout whFields, svFields;
    private boolean loading;
    private EditText tgToken, tgChat, whUrl, whHeaders, whBody, srvUrls, srvToken, exclude, include, qStart, qEnd;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        L.init(this);
        ui = new Ui(this);
        getWindow().setStatusBarColor(Ui.PAPER);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);

        LinearLayout page = ui.column(20, 18);
        page.setBackgroundColor(Ui.PAPER);

        // ── 머리 ──
        page.addView(ui.kicker("Joy Bridge · " + L.t("무료 · 오픈소스", "Free · Open source")));
        page.addView(ui.masthead(L.t("알림을,\n원하는 곳으로.", "Your notifications,\nwherever you want.")));
        page.addView(ui.deck(L.t("카톡·문자·메신저 알림을 텔레그램이나 내 서버로 보내 줍니다. 광고도, 기간 제한도 없습니다.",
                "Forward KakaoTalk, SMS and messenger notifications to Telegram or your own server. No ads, no time limits.")));
        page.addView(ui.primary(L.t("처음이세요? 따라하기 (5분)", "New here? Tutorial (5 min)"), v ->
                startActivity(new Intent(this, Tutorial.class))));
        page.addView(ui.rule(true));

        status = ui.body("");
        LinearLayout stCard = ui.card();
        master = ui.toggle(L.t("전달 켜기", "Forwarding on"));
        master.setOnCheckedChangeListener((v, on) -> { if (loading) return; Prefs.put(this, "enabled_master", on); refresh(); });
        stCard.addView(master);
        stCard.addView(status);
        page.addView(stCard);

        // ── 01 전달 방식 ──
        page.addView(ui.kicker("01 · " + L.t("어디로 보낼까요", "Destination")));
        page.addView(ui.h2(L.t("전달 방식", "Where to send")));
        page.addView(ui.small(L.t("하나만 켜도 됩니다. 처음이라면 텔레그램을 권합니다 — 서버가 필요 없습니다.",
                "One is enough. New here? Start with Telegram — no server needed.")));

        LinearLayout tg = ui.card();
        tgOn = ui.toggle(L.t("텔레그램으로 바로", "Straight to Telegram"));
        tg.addView(tgOn);
        tg.addView(ui.small(L.t("① 텔레그램에서 @BotFather → /newbot 으로 내 봇 만들기\n② 받은 토큰을 아래에 붙여넣기\n③ 내 봇에게 아무 말이나 보낸 뒤 ‘chat ID 찾기’",
                "① In Telegram, open @BotFather → /newbot\n② Paste the bot token below\n③ Send any message to your bot, then tap ‘Find chat ID’")));
        tg.addView(ui.label(L.t("봇 토큰", "Bot token")));
        tgToken = ui.input("123456789:AA…", true, false, false);
        tg.addView(tgToken);
        tg.addView(ui.label("Chat ID"));
        tgChat = ui.input(L.t("자동으로 찾기 버튼을 누르세요", "Tap find below"), false, false, false);
        tg.addView(tgChat);
        tg.addView(ui.ghost(L.t("chat ID 찾기", "Find chat ID"), v -> findChat()));
        page.addView(tg);

        LinearLayout wh = ui.card();
        whOn = ui.toggle(L.t("웹훅 (고급)", "Webhook (advanced)"));
        wh.addView(whOn);
        wh.addView(ui.small(L.t("선택 사항 — 텔레그램만 쓰면 꺼 두세요. URL은 n8n·Make·Home Assistant에서 ‘웹훅’ 트리거를 만들면 나오는 주소입니다.",
                "Optional — leave it off if you only use Telegram. The URL is what n8n, Make or Home Assistant gives you when you create a ‘Webhook’ trigger.")));
        whFields = ui.column(0, 0);
        wh.addView(whFields);
        whFields.addView(ui.small(L.t("n8n · Make · Home Assistant · 내 서버 등 아무 주소로 POST 합니다. {{app_name}} {{sender}} {{text}} {{time}} {{package}} 를 바꿔 넣습니다.",
                "POSTs to any URL (n8n, Make, Home Assistant, your server). Placeholders: {{app_name}} {{sender}} {{text}} {{time}} {{package}}")));
        whFields.addView(ui.label("URL"));
        whUrl = ui.input("https://example.com/hook", false, false, false);
        whUrl.setInputType(InputType.TYPE_TEXT_VARIATION_URI);
        whFields.addView(whUrl);
        whFields.addView(ui.label(L.t("헤더 (한 줄에 하나, 이름: 값)", "Headers (one per line, Name: value)")));
        whHeaders = ui.input("Authorization: Bearer …", false, true, true);
        whFields.addView(whHeaders);
        whFields.addView(ui.label(L.t("본문 형식", "Body template")));
        whBody = ui.input("", false, true, true);
        whFields.addView(whBody);
        whFields.addView(ui.ghost(L.t("기본 형식으로 되돌리기", "Reset to default"), v -> whBody.setText(Prefs.DEFAULT_WEBHOOK_BODY)));
        page.addView(wh);

        LinearLayout sv = ui.card();
        srvOn = ui.toggle(L.t("Joy Bridge 서버 (AI 비서)", "Joy Bridge server (AI assistant)"));
        sv.addView(srvOn);
        sv.addView(ui.small(L.t("Joy Bridge 서버를 설치한 경우에만 (깃허브 안내). 설치가 끝나면 설정 코드가 텔레그램으로 옵니다. 다시 받으려면 서버에서 ‘bash manage.sh code’.",
                "Only if you installed the Joy Bridge server (see GitHub). The setup code arrives in Telegram when the install finishes; to get it again, run ‘bash manage.sh code’ on the server.")));
        svFields = ui.column(0, 0);
        sv.addView(svFields);
        svFields.addView(ui.small(L.t("내 컴퓨터에 서버를 설치하면 AI가 요약하고 일정·답장 초안까지 만들어 줍니다. 서버에서 받은 설정 코드를 붙여넣으세요.",
                "Install the server on your own computer and AI will summarize and draft replies. Paste the setup code from the server.")));
        svFields.addView(ui.primary(L.t("설정 코드 붙여넣기", "Paste setup code"), v -> pasteCode()));
        svFields.addView(ui.label(L.t("서버 주소 (한 줄에 하나, 위에서부터 시도)", "Server URLs (one per line, tried in order)")));
        srvUrls = ui.input("http://192.168.0.10:8077/notify", false, true, true);
        svFields.addView(srvUrls);
        svFields.addView(ui.label(L.t("토큰", "Token")));
        srvToken = ui.input("", true, false, false);
        svFields.addView(srvToken);
        srvReply = ui.toggle(L.t("답장 보내기", "Send replies"));
        svFields.addView(srvReply);
        svFields.addView(ui.small(L.t("텔레그램에서 확인 코드로 승인한 카톡·문자·슬랙 답장을 이 폰이 그 알림의 ‘답장’ 칸으로 대신 보냅니다. 알림이 폰에 남아 있어야 하며, 결과는 텔레그램으로 옵니다.",
                "Replies you approve in Telegram (with the confirmation code) are sent from this phone through the notification’s Reply box. The notification must still be on the phone; the result comes back in Telegram.")));
        page.addView(sv);

        // ── 02 앱과 규칙 ──
        page.addView(ui.kicker("02 · " + L.t("무엇을 보낼까요", "What to send")));
        page.addView(ui.h2(L.t("앱과 규칙", "Apps & rules")));
        appsLine = ui.body("");
        page.addView(appsLine);
        page.addView(ui.ghost(L.t("앱 고르기", "Choose apps"), v -> pickApps()));
        page.addView(ui.label(L.t("제외 단어 — 들어 있으면 보내지 않음 (쉼표 구분)", "Exclude words — skip if present (comma separated)")));
        exclude = ui.input(L.t("인증번호,(광고)", "verification code"), false, false, false);
        page.addView(exclude);
        page.addView(ui.label(L.t("포함 단어 — 비우면 전부, 적으면 이 단어가 있을 때만", "Include words — empty = all, otherwise only these")));
        include = ui.input(L.t("예: 회의,마감,엄마", "e.g. meeting,deadline"), false, false, false);
        page.addView(include);
        quietOn = ui.toggle(L.t("조용한 시간 (소리 없이 보내기)", "Quiet hours (send silently)"));
        LinearLayout qc = ui.card();
        qc.addView(quietOn);
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        qStart = ui.input("23", false, false, false);
        qEnd = ui.input("7", false, false, false);
        qStart.setInputType(InputType.TYPE_CLASS_NUMBER);
        qEnd.setInputType(InputType.TYPE_CLASS_NUMBER);
        LinearLayout.LayoutParams half = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1);
        row.addView(qStart, half);
        row.addView(ui.tv("  " + L.t("시부터", "h to") + "  ", 14, Ui.MUTED, Ui.SANS));
        row.addView(qEnd, half);
        row.addView(ui.tv("  " + L.t("시까지", "h"), 14, Ui.MUTED, Ui.SANS));
        qc.addView(row);
        page.addView(qc);

        // ── 03 권한 ──
        page.addView(ui.kicker("03 · " + L.t("처음 한 번", "One-time setup")));
        page.addView(ui.h2(L.t("권한", "Permissions")));
        page.addView(ui.ghost(L.t("① 알림 접근 허용하기", "① Allow notification access"), v ->
                startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))));
        page.addView(ui.small(L.t("‘제한된 설정’이라며 막히면: 휴대폰 설정 → 애플리케이션 → Joy Bridge → 오른쪽 위 ⋮ → 제한된 설정 허용 → 다시 ①",
                "If blocked as a ‘restricted setting’: Settings → Apps → Joy Bridge → ⋮ (top right) → Allow restricted settings → try ① again")));
        page.addView(ui.ghost(L.t("② 배터리 최적화에서 빼기", "② Exclude from battery optimization"), v ->
                startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS))));
        page.addView(ui.small(L.t("Joy Bridge를 ‘제한 없음’ 또는 ‘최적화 안 함’으로. 안 하면 휴대폰이 앱을 재워 알림을 놓칩니다.",
                "Set Joy Bridge to ‘Unrestricted’. Otherwise the phone may put it to sleep and miss notifications.")));

        // ── 04 시험과 기록 ──
        page.addView(ui.kicker("04 · " + L.t("확인", "Check")));
        page.addView(ui.h2(L.t("시험과 기록", "Test & history")));
        page.addView(ui.primary(L.t("저장하고 테스트 보내기", "Save & send a test"), v -> testSend()));
        page.addView(ui.ghost(L.t("최근 전송 기록 50건", "Last 50 deliveries"), v -> showLog()));
        page.addView(ui.ghost(L.t("설정 내보내기 (클립보드)", "Export settings (clipboard)"), v -> exportSettings()));
        page.addView(ui.ghost(L.t("설정 가져오기 (클립보드)", "Import settings (clipboard)"), v -> importSettings()));

        // ── 05 사용 예시 ──
        page.addView(ui.kicker("05 · " + L.t("이렇게 씁니다", "Examples")));
        page.addView(ui.h2(L.t("사용 예시", "How people use it")));
        example(page, L.t("부모님 카톡 놓치지 않기", "Never miss family messages"),
                L.t("텔레그램 켜기 → 앱: 카카오톡 → 포함 단어: 엄마,아빠. 회의 중에도 노트북 텔레그램으로 바로 봅니다.",
                        "Telegram on → app: KakaoTalk → include: Mom,Dad. See them on your laptop during meetings."));
        example(page, L.t("업무폰 문자를 개인폰으로", "Work phone SMS to your own phone"),
                L.t("업무폰에 설치 → 텔레그램 켜기 → 앱: 삼성 메시지. 업무폰을 두고 다녀도 문자를 받습니다.",
                        "Install on the work phone → Telegram on → app: Messages. Get texts while the work phone stays home."));
        example(page, L.t("AI 비서와 연결", "Connect an AI assistant"),
                L.t("서버를 설치 → 설정 코드 붙여넣기. 메일·카톡을 AI가 요약하고 답장 초안을 텔레그램으로 보내 줍니다.",
                        "Install the server → paste the setup code. AI summarizes mail and chats and drafts replies in Telegram."));

        // ── 꼬리 ──
        page.addView(ui.rule(true));
        page.addView(ui.kicker(L.t("만든 사람 · 후원", "Made by · Support")));
        page.addView(ui.body(L.t("제작 mkang · MIT 라이선스 · 버전 ", "By mkang · MIT License · version ") + version()));
        page.addView(ui.small(L.t("이 프로젝트가 도움이 되셨다면 커피 한잔으로 응원해 주세요. 후원금은 앱·서버 유지, 하드웨어 개선, 매뉴얼 제작, 프로젝트 유지에 사용됩니다.",
                "If this helped you, consider buying me a coffee. Support goes to app/server upkeep, hardware, manuals and maintenance.")));
        page.addView(ui.ghost(L.t("카카오페이 (국내)", "KakaoPay (Korea)"), v -> open("https://qr.kakaopay.com/Ej8qYaJqu")));
        page.addView(ui.ghost("Ko-fi", v -> open("https://ko-fi.com/aurum428")));
        page.addView(ui.ghost("PayPal.Me", v -> open("https://paypal.me/aurum428")));
        page.addView(ui.ghost(L.t("문의 메일", "Contact"), v ->
                open("mailto:kakakaminho@gmail.com?subject=" + Uri.encode("[Joy Bridge] "))));
        page.addView(ui.ghost(L.t("소스 코드 · 개인정보 처리방침", "Source code · Privacy policy"), v -> open(REPO)));
        page.addView(ui.small(L.t("후원은 자발적인 응원이며, 상품 구매·서비스 계약·유료 구독이 아닙니다. 이 앱은 알림 내용을 제작자에게 보내지 않습니다.",
                "Support is voluntary and is not a purchase or subscription. This app never sends your notifications to the developer.")));

        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(Ui.PAPER);
        scroll.addView(page);
        setContentView(scroll);
        load();
        if (b == null && !Tutorial.seen(this)) startActivity(new Intent(this, Tutorial.class));
    }

    private void example(LinearLayout page, String title, String text) {
        LinearLayout c = ui.card();
        c.addView(ui.h3(title));
        c.addView(ui.body(text));
        page.addView(c);
    }

    @Override protected void onResume() { super.onResume(); load(); refresh(); }  // 튜토리얼에서 입력한 값 반영
    @Override protected void onPause() { save(); super.onPause(); }

    // ── 저장/불러오기 ──
    private void load() {
        loading = true;
        master.setChecked(!Prefs.p(this).contains("enabled_master") || Prefs.b(this, "enabled_master"));
        tgOn.setChecked(Prefs.b(this, "tg_on"));
        tgToken.setText(Prefs.s(this, "tg_token"));
        tgChat.setText(Prefs.s(this, "tg_chat"));
        whOn.setChecked(Prefs.b(this, "wh_on"));
        whUrl.setText(Prefs.s(this, "wh_url"));
        whHeaders.setText(Prefs.s(this, "wh_headers"));
        whBody.setText(Prefs.s(this, "wh_body", Prefs.DEFAULT_WEBHOOK_BODY));
        srvOn.setChecked(Prefs.b(this, "srv_on"));
        srvUrls.setText(Prefs.s(this, "srv_urls"));
        srvToken.setText(Prefs.s(this, "srv_token"));
        srvReply.setChecked(Prefs.p(this).getBoolean("srv_reply", true));
        exclude.setText(Prefs.s(this, "exclude", "인증번호,(광고),verification code"));
        include.setText(Prefs.s(this, "include"));
        quietOn.setChecked(Prefs.b(this, "quiet_on"));
        qStart.setText(String.valueOf(Prefs.i(this, "quiet_start", 23)));
        qEnd.setText(String.valueOf(Prefs.i(this, "quiet_end", 7)));
        for (Switch s : new Switch[]{tgOn, whOn, srvOn, quietOn, srvReply})
            s.setOnCheckedChangeListener((v, on) -> { if (loading) return; save(); refresh(); });
        loading = false;
    }

    private void save() {
        Prefs.put(this, "tg_on", tgOn.isChecked());
        Prefs.put(this, "tg_token", tgToken.getText().toString());
        Prefs.put(this, "tg_chat", tgChat.getText().toString());
        Prefs.put(this, "wh_on", whOn.isChecked());
        Prefs.put(this, "wh_url", whUrl.getText().toString());
        Prefs.put(this, "wh_headers", whHeaders.getText().toString());
        Prefs.put(this, "wh_body", whBody.getText().toString());
        Prefs.put(this, "srv_on", srvOn.isChecked());
        Prefs.put(this, "srv_urls", srvUrls.getText().toString());
        Prefs.put(this, "srv_token", srvToken.getText().toString());
        Prefs.put(this, "srv_reply", srvReply.isChecked());
        Prefs.put(this, "exclude", exclude.getText().toString());
        Prefs.put(this, "include", include.getText().toString());
        Prefs.put(this, "quiet_on", quietOn.isChecked());
        Prefs.put(this, "quiet_start", hour(qStart, 23));
        Prefs.put(this, "quiet_end", hour(qEnd, 7));
    }

    private int hour(EditText e, int def) {
        try { int h = Integer.parseInt(e.getText().toString().trim()); return h >= 0 && h <= 23 ? h : def; }
        catch (Exception x) { return def; }
    }

    private void refresh() {
        if (status == null) return;
        whFields.setVisibility(whOn.isChecked() ? View.VISIBLE : View.GONE);
        svFields.setVisibility(srvOn.isChecked() ? View.VISIBLE : View.GONE);
        String enabled = Settings.Secure.getString(getContentResolver(), "enabled_notification_listeners");
        boolean granted = enabled != null && enabled.contains(getPackageName());
        List<String> dests = new ArrayList<>();
        if (Prefs.b(this, "tg_on")) dests.add(Sender.name(Sender.TG));
        if (Prefs.b(this, "wh_on")) dests.add(Sender.name(Sender.WH));
        if (Prefs.b(this, "srv_on")) dests.add(Sender.name(Sender.SV));
        Set<String> apps = Prefs.apps(this);
        status.setText(
                (granted ? "● " + L.t("알림 접근 허용됨", "Notification access granted")
                         : "○ " + L.t("알림 접근 필요 → 03 단계", "Needs notification access → step 03")) + "\n"
              + (dests.isEmpty() ? "○ " + L.t("전달 방식 없음 → 01 단계", "No destination → step 01")
                                 : "● " + L.t("보낼 곳: ", "Sending to: ") + String.join(", ", dests)) + "\n"
              + (apps.isEmpty() ? "○ " + L.t("고른 앱 없음 → 02 단계", "No apps chosen → step 02")
                                : "● " + L.t("앱 ", "Apps: ") + apps.size() + L.t("개", "")) + "\n"
              + L.t("마지막: ", "Last: ") + Prefs.s(this, "last", L.t("아직 없음", "none yet"))
              + (Sender.queueSize(this) > 0 ? "\n" + L.t("대기 중 ", "Waiting: ") + Sender.queueSize(this) : ""));
        List<String> names = new ArrayList<>();
        for (String p : apps) names.add(Prefs.label(this, p));
        Collections.sort(names);
        appsLine.setText(names.isEmpty() ? L.t("고른 앱이 없습니다.", "No apps chosen.") : String.join(" · ", names));
    }

    // ── 동작 ──
    private void findChat() {
        String tok = tgToken.getText().toString().trim();
        if (tok.isEmpty()) { toast(L.t("봇 토큰을 먼저 넣으세요", "Enter the bot token first")); return; }
        save();
        toast(L.t("확인 중…", "Checking…"));
        new Thread(() -> {
            String bot = Sender.botName(tok);
            runOnUiThread(() -> {
                if (bot.startsWith("ERR:")) { alert(L.t("chat ID", "Chat ID"), bot.substring(4)); return; }
                AlertDialog wait = new AlertDialog.Builder(this)
                        .setTitle(L.t("봇 확인됨: ", "Bot confirmed: ") + bot)
                        .setMessage(L.t("기다리는 중… 텔레그램에서 ‘시작’을 누르세요 (최대 60초)", "Waiting… tap START in Telegram (up to 60 s)"))
                        .setPositiveButton(L.t("내 봇 열기", "Open my bot"), null)
                        .setNegativeButton(L.t("닫기", "Close"), null)
                        .create();
                wait.setOnShowListener(d -> wait.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> open(Sender.botLink(bot))));
                wait.show();
                new Thread(() -> {
                    String r = Sender.findTelegramChat(tok, 60);
                    runOnUiThread(() -> {
                        if (isFinishing()) return;
                        wait.dismiss();
                        if (r.startsWith("ERR:")) { alert(L.t("chat ID", "Chat ID"), r.substring(4)); return; }
                        tgChat.setText(r);
                        tgOn.setChecked(true);
                        save(); refresh();
                        alert(L.t("찾았습니다", "Found"), L.t("chat ID ", "Chat ID ") + r + L.t(" 를 넣었습니다. 테스트를 보내 보세요.", " filled in. Send a test."));
                    });
                }).start();
            });
        }).start();
    }

    private void pasteCode() {
        String err = Prefs.applySetupCode(this, clip());
        if (err != null) { alert(L.t("설정 코드", "Setup code"), err); return; }
        load(); refresh();
        toast(L.t("서버 연결 정보를 넣었습니다", "Server settings applied"));
    }

    private void testSend() {
        save();
        toast(L.t("보내는 중…", "Sending…"));
        new Thread(() -> {
            String r = Sender.test(getApplicationContext());
            runOnUiThread(() -> { alert(L.t("테스트 결과", "Test result"), r); refresh(); });
        }).start();
    }

    private void showLog() {
        TextView t = ui.tv(Sender.logText(this), 13, Ui.INK, Ui.MONO);
        t.setPadding(ui.dp(18), ui.dp(12), ui.dp(18), ui.dp(12));
        t.setTextIsSelectable(true);
        ScrollView s = new ScrollView(this);
        s.addView(t);
        new AlertDialog.Builder(this).setTitle(L.t("최근 전송 기록", "Recent deliveries"))
                .setView(s).setPositiveButton("OK", null).show();
    }

    private void exportSettings() {
        save();
        ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        cm.setPrimaryClip(ClipData.newPlainText("joybridge", Prefs.export(this)));
        alert(L.t("내보냈습니다", "Exported"), L.t("설정이 클립보드에 복사됐습니다.\n⚠ 봇 토큰 같은 비밀값이 들어 있으니 다른 사람에게 보내지 마세요.",
                "Settings copied to clipboard.\n⚠ It contains secrets such as your bot token. Don't share it."));
    }

    private void importSettings() {
        String err = Prefs.importJson(this, clip() == null ? "" : clip());
        if (err != null) { alert(L.t("가져오기", "Import"), err); return; }
        load(); refresh();
        toast(L.t("설정을 가져왔습니다", "Settings imported"));
    }

    private void pickApps() { AppPicker.show(this, this::refresh); }

    // ── 도우미 ──
    private String clip() {
        ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        ClipData d = cm == null ? null : cm.getPrimaryClip();
        return d != null && d.getItemCount() > 0 && d.getItemAt(0).getText() != null ? d.getItemAt(0).getText().toString() : null;
    }

    private void open(String url) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); }
        catch (Exception e) { toast(url); }
    }

    private String version() {
        try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return ""; }
    }

    private void alert(String title, String msg) {
        new AlertDialog.Builder(this).setTitle(title).setMessage(msg).setPositiveButton("OK", null).show();
    }

    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }
}
