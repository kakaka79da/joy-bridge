package io.github.kakaka79da.joybridge;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.os.PowerManager;
import android.text.Editable;
import android.text.TextWatcher;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** 처음 실행 때 보여 주는 6쪽짜리 따라하기 — 토큰·chat ID·앱·권한·시험을 이 화면에서 바로 한다. */
public class Tutorial extends Activity {

    static final int PAGES = 6;
    private Ui ui;
    private int step = 0;
    private LinearLayout body, progress;
    private TextView counter;
    private Button prev, next;
    private ScrollView scroll;

    static boolean seen(Activity a) { return Prefs.b(a, "tutorial_done"); }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        L.init(this);
        ui = new Ui(this);
        getWindow().setStatusBarColor(Ui.PAPER);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
        if (b != null) step = b.getInt("step", 0);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Ui.PAPER);

        // 위: 단계 표시 + 건너뛰기
        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        top.setPadding(ui.dp(20), ui.dp(14), ui.dp(12), 0);
        counter = ui.tv("", 11, Ui.RED, Ui.SANS_M);
        counter.setLetterSpacing(0.14f);
        top.addView(counter, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
        TextView skip = ui.tv(L.t("건너뛰기", "Skip"), 14, Ui.MUTED, Ui.SANS_M);
        skip.setPadding(ui.dp(12), ui.dp(10), ui.dp(12), ui.dp(10));
        skip.setOnClickListener(v -> done());
        top.addView(skip);
        root.addView(top);

        progress = new LinearLayout(this);
        progress.setPadding(ui.dp(20), ui.dp(4), ui.dp(20), 0);
        root.addView(progress);

        // 가운데: 본문
        scroll = new ScrollView(this);
        body = ui.column(20, 8);
        scroll.addView(body);
        root.addView(scroll, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));

        // 아래: 이전 / 다음
        LinearLayout nav = new LinearLayout(this);
        nav.setPadding(ui.dp(20), ui.dp(8), ui.dp(20), ui.dp(18));
        prev = ui.ghost(L.t("이전", "Back"), v -> go(step - 1));
        next = ui.primary("", v -> { if (step == PAGES - 1) done(); else go(step + 1); });
        LinearLayout.LayoutParams lp1 = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1);
        lp1.setMarginEnd(ui.dp(5));
        LinearLayout.LayoutParams lp2 = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 2);
        lp2.setMarginStart(ui.dp(5));
        nav.addView(prev, lp1);
        nav.addView(next, lp2);
        root.addView(nav);

        setContentView(root);
        go(step);
    }

    @Override protected void onSaveInstanceState(Bundle o) { super.onSaveInstanceState(o); o.putInt("step", step); }

    @Override protected void onResume() {
        super.onResume();
        if (body != null && (step == 3 || step == 4)) go(step);   // 앱 선택·권한 화면에서 돌아오면 상태 갱신
    }

    @Override public void onBackPressed() { if (step > 0) go(step - 1); else done(); }

    private void done() {
        Prefs.put(this, "tutorial_done", true);
        finish();
    }

    private void go(int s) {
        step = Math.max(0, Math.min(PAGES - 1, s));
        counter.setText((L.t("따라하기 · ", "Tutorial · ") + (step + 1) + " / " + PAGES).toUpperCase());
        progress.removeAllViews();
        for (int i = 0; i < PAGES; i++) {
            View bar = new View(this);
            bar.setBackgroundColor(i <= step ? Ui.RED : Ui.RULE);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, ui.dp(3), 1);
            lp.setMarginStart(i == 0 ? 0 : ui.dp(3));
            progress.addView(bar, lp);
        }
        prev.setVisibility(step == 0 ? View.INVISIBLE : View.VISIBLE);
        next.setText(step == PAGES - 1 ? L.t("시작하기", "Get started") : L.t("다음", "Next"));
        body.removeAllViews();
        page(step);
        scroll.scrollTo(0, 0);
    }

    // ── 각 쪽 ──
    private void page(int s) {
        switch (s) {
            case 0:
                head("00", L.t("알림을 다른 곳으로\n이어 주는 다리.", "A bridge for your\nnotifications."),
                        L.t("휴대폰에 뜬 알림을 텔레그램이나 내 서버로 그대로 보내 줍니다.", "It copies the notifications on your phone to Telegram or your own server."));
                flow(L.t("카카오톡 · 문자 알림", "KakaoTalk · SMS"), "Joy Bridge", L.t("텔레그램 · 내 서버", "Telegram · your server"));
                point(L.t("걸리는 시간", "Time"), L.t("약 5분", "About 5 minutes"));
                point(L.t("준비물", "You need"), L.t("텔레그램 앱 (PC나 다른 폰에서 받을 곳)", "Telegram (where you'll read them)"));
                point(L.t("비용", "Cost"), L.t("무료 · 광고 없음 · 기간 제한 없음", "Free · no ads · no time limit"));
                note(L.t("알림 내용은 내가 정한 곳으로만 갑니다. 제작자에게는 아무것도 보내지 않습니다.",
                        "Your notifications only go where you choose. Nothing is sent to the developer."));
                break;
            case 1:
                head("01", L.t("텔레그램에\n내 봇 만들기.", "Make your own\nTelegram bot."),
                        L.t("알림을 받아 줄 ‘우편함’을 만드는 단계입니다. 한 번만 하면 됩니다.", "This is your mailbox for notifications. Do it once."));
                stepItem("①", L.t("아래 버튼으로 @BotFather를 엽니다", "Open @BotFather with the button below"));
                stepItem("②", L.t("/newbot 을 보냅니다", "Send /newbot"));
                stepItem("③", L.t("봇 이름, 그다음 ‘…bot’으로 끝나는 아이디를 정합니다\n예: 우리집알림 → myhome_alert_bot", "Pick a name, then a username ending in ‘bot’\ne.g. myhome_alert_bot"));
                stepItem("④", L.t("받은 토큰 123456789:AA… 을 길게 눌러 복사합니다", "Long-press the token 123456789:AA… and copy it"));
                stepItem("⑤", L.t("이 화면으로 돌아와 ‘붙여넣기 · 확인’ 누르기", "Come back here and tap ‘Paste & check’"));
                body.addView(ui.primary(L.t("@BotFather 열기", "Open @BotFather"), v -> open("https://t.me/BotFather")));
                tokenBox();
                note(L.t("⚠ 토큰은 비밀번호와 같습니다. 다른 사람에게 보내지 마세요.", "⚠ The token is like a password. Never share it."));
                break;
            case 2:
                head("02", L.t("봇이 나를\n찾게 하기.", "Let your bot\nfind you."),
                        L.t("버튼 두 번이면 됩니다: 봇을 열고, Joy Bridge가 나를 찾게 하세요.", "Two taps: open your bot, then let Joy Bridge find you."));
                chatBox();
                note(L.t("‘찾지 못함’이 뜨면 ②를 다시 하고 몇 초 뒤 눌러 보세요.", "If it can't find you, repeat ② and try again in a few seconds."));
                break;
            case 3:
                head("03", L.t("보낼 앱\n고르기.", "Choose which\napps."),
                        L.t("‘02 · 앱과 규칙’ 칸입니다. 처음엔 카카오톡과 문자가 켜져 있습니다.", "Section ‘02 · Apps & rules’. KakaoTalk and SMS are on by default."));
                appsBox();
                stepItem("①", L.t("‘앱 고르기’ → ★ 표시된 자주 쓰는 앱 중에서 체크", "‘Choose apps’ → tick the ★ popular ones"));
                stepItem("②", L.t("제외 단어: 인증번호, (광고) 는 이미 걸러집니다", "Exclude words: verification codes and ads are already filtered"));
                stepItem("③", L.t("포함 단어를 적으면 그 단어가 있을 때만 보냅니다\n예: 엄마,아빠,팀장", "Include words: only forward when present\ne.g. Mom,Dad,boss"));
                stepItem("④", L.t("밤에는 ‘조용한 시간’으로 소리 없이 받기", "Use ‘Quiet hours’ for silent delivery at night"));
                break;
            case 4:
                head("04", L.t("권한 두 개\n허용하기.", "Allow two\npermissions."),
                        L.t("알림을 읽으려면 휴대폰의 허락이 필요합니다. 지금 바로 눌러서 할 수 있습니다.", "The phone must allow Joy Bridge to read notifications. Do it right here."));
                permStatus();
                body.addView(ui.primary(L.t("① 알림 접근 허용 → Joy Bridge 켜기", "① Notification access → turn on Joy Bridge"), v ->
                        startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))));
                note(L.t("‘제한된 설정’이라고 막히면\n휴대폰 설정 → 애플리케이션 → Joy Bridge → 오른쪽 위 ⋮ → ‘제한된 설정 허용’ → 다시 ①",
                        "Blocked as a ‘restricted setting’?\nSettings → Apps → Joy Bridge → ⋮ → ‘Allow restricted settings’ → try ① again"));
                body.addView(ui.ghost(L.t("② 배터리 최적화에서 빼기", "② Exclude from battery optimization"), v ->
                        startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS))));
                note(L.t("Joy Bridge를 ‘제한 없음’으로. 안 하면 휴대폰이 앱을 재워 알림을 놓칩니다.",
                        "Set Joy Bridge to ‘Unrestricted’, or the phone may put it to sleep."));
                break;
            default:
                head("05", L.t("시험 한 번,\n그리고 끝.", "One test,\nand you're done."),
                        L.t("‘04 · 확인’ 칸의 ‘저장하고 테스트 보내기’를 누르세요.", "Tap ‘Save & send a test’ in section ‘04 · Check’."));
                testBox();
                stepItem("✓", L.t("도착했다면 설정 끝. 이제 카톡이 오면 텔레그램에도 옵니다.", "If it arrived, you're set. New chats will show up in Telegram too."));
                stepItem("?", L.t("안 오면 ‘최근 전송 기록’에서 이유를 확인하세요.", "Nothing? Check ‘Recent deliveries’ for the reason."));
                stepItem("+", L.t("AI 요약·답장 초안까지 원하면 무료 서버를 설치하세요 (깃허브 안내).", "Want AI summaries and reply drafts? Install the free server (see GitHub)."));
                body.addView(ui.ghost(L.t("서버 설치 안내 보기", "Server setup guide"), v -> open(MainActivity.REPO)));
                note(L.t("이 화면은 설정 맨 위 ‘따라하기’ 버튼으로 언제든 다시 볼 수 있습니다.", "Open this again any time from ‘Tutorial’ at the top of settings."));
        }
    }

    // ── 바로 입력하는 칸 ──
    private TextView status(String s, boolean ok) {
        TextView t = ui.tv(s, 14, ok ? Ui.OK : Ui.RED, Ui.SANS_M);
        t.setPadding(0, ui.dp(4), 0, ui.dp(4));
        return t;
    }

    private void setStatus(TextView t, String s, boolean ok) { t.setText(s); t.setTextColor(ok ? Ui.OK : Ui.RED); }

    /** 1쪽 — 봇 토큰 붙여넣기 · 확인 */
    private void tokenBox() {
        LinearLayout card = ui.card();
        card.addView(ui.label(L.t("봇 토큰", "Bot token")));
        EditText tok = ui.input("123456789:AA…", true, false, true);
        tok.setText(Prefs.s(this, "tg_token"));
        card.addView(tok);
        String bot = Prefs.s(this, "tg_bot");
        TextView st = status(bot.isEmpty() ? "" : "✓ " + L.t("봇 확인됨: ", "Bot confirmed: ") + bot, true);
        card.addView(ui.primary(L.t("붙여넣기 · 확인", "Paste & check"), v -> {
            String c = clip();
            if (c != null && c.trim().matches("\\d{6,12}:[\\w-]{20,}")) tok.setText(c.trim());
            String t = tok.getText().toString().trim();
            if (t.isEmpty()) { setStatus(st, L.t("봇 토큰을 먼저 넣으세요", "Enter the bot token first"), false); return; }
            setStatus(st, L.t("확인 중…", "Checking…"), true);
            new Thread(() -> {
                String r = Sender.botName(t);
                runOnUiThread(() -> {
                    if (r.startsWith("ERR:")) { setStatus(st, "✗ " + r.substring(4), false); return; }
                    Prefs.put(this, "tg_token", t);
                    Prefs.put(this, "tg_bot", r);
                    Prefs.put(this, "tg_on", true);
                    setStatus(st, "✓ " + L.t("봇 확인됨: ", "Bot confirmed: ") + r, true);
                });
            }).start();
        }));
        card.addView(st);
        body.addView(card);
    }

    /** 2쪽 — 내 봇 열기 → chat ID 자동 찾기 (최대 60초) · 직접 입력 */
    private void chatBox() {
        String tok = Prefs.s(this, "tg_token"), bot = Prefs.s(this, "tg_bot");
        LinearLayout card = ui.card();
        TextView st = status("", true);
        EditText chat = ui.input("123456789", false, false, true);
        chat.setText(Prefs.s(this, "tg_chat"));
        chat.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int b, int c) { }
            public void onTextChanged(CharSequence s, int a, int b, int c) { }
            public void afterTextChanged(Editable e) { Prefs.put(Tutorial.this, "tg_chat", e.toString().trim()); }
        });
        card.addView(ui.primary("① " + L.t("내 봇 열기", "Open my bot"), v -> {
            if (bot.isEmpty()) setStatus(st, L.t("먼저 앞 쪽에서 봇 토큰을 확인하세요.", "Check the bot token on the previous page first."), false);
            else open(Sender.botLink(bot));
        }));
        card.addView(ui.small(L.t("텔레그램에서 ‘시작’(또는 아무 말)을 누른 뒤 돌아와 ②를 누르세요.", "In Telegram, tap START (or send any message), then come back and tap ②.")));
        Button find = ui.ghost("② " + L.t("chat ID 자동으로 찾기", "Find chat ID automatically"), null);
        find.setOnClickListener(v -> {
            if (tok.isEmpty()) { setStatus(st, L.t("먼저 앞 쪽에서 봇 토큰을 확인하세요.", "Check the bot token on the previous page first."), false); return; }
            find.setEnabled(false);
            setStatus(st, L.t("기다리는 중… 텔레그램에서 ‘시작’을 누르세요 (최대 60초)", "Waiting… tap START in Telegram (up to 60 s)"), true);
            new Thread(() -> {
                String r = Sender.findTelegramChat(tok, 60);
                runOnUiThread(() -> {
                    find.setEnabled(true);
                    if (r.startsWith("ERR:")) { setStatus(st, "✗ " + r.substring(4), false); return; }
                    chat.setText(r);
                    Prefs.put(this, "tg_on", true);
                    setStatus(st, "✓ " + L.t("저장됨 — chat ID ", "Saved — chat ID ") + r, true);
                });
            }).start();
        });
        card.addView(find);
        card.addView(st);
        card.addView(ui.label(L.t("chat ID (직접 입력도 가능)", "Chat ID (you can also type it)")));
        card.addView(chat);
        body.addView(card);
    }

    /** 3쪽 — 지금 고른 앱 + 앱 고르기 */
    private void appsBox() {
        LinearLayout card = ui.card();
        java.util.List<String> names = new java.util.ArrayList<>();
        for (String p : Prefs.apps(this)) names.add(Prefs.label(this, p));
        java.util.Collections.sort(names);
        card.addView(ui.label(L.t("지금 선택됨: ", "Currently selected: ").trim()));
        card.addView(ui.body(names.isEmpty() ? L.t("고른 앱이 없습니다.", "No apps chosen.") : String.join(" · ", names)));
        card.addView(ui.primary(L.t("앱 고르기", "Choose apps"), v -> AppPicker.show(this, () -> go(step))));
        body.addView(card);
    }

    /** 4쪽 — 권한 상태 (돌아오면 자동 갱신) */
    private void permStatus() {
        String en = Settings.Secure.getString(getContentResolver(), "enabled_notification_listeners");
        boolean n = en != null && en.contains(getPackageName());
        PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
        boolean bat = pm != null && pm.isIgnoringBatteryOptimizations(getPackageName());
        LinearLayout card = ui.card();
        card.addView(status(n ? "✓ " + L.t("알림 접근 허용됨", "Notification access granted") : L.t("○ 아직 허용 안 됨", "○ Not allowed yet"), n));
        card.addView(status(bat ? L.t("✓ 배터리: 제한 없음", "✓ Battery: unrestricted") : L.t("○ 배터리: 제한될 수 있음", "○ Battery: may be restricted"), bat));
        body.addView(card);
    }

    /** 5쪽 — 테스트 보내기 · 결과 */
    private void testBox() {
        LinearLayout card = ui.card();
        TextView st = status("", true);
        Button b = ui.primary(L.t("테스트 보내기", "Send test"), null);
        b.setOnClickListener(v -> {
            b.setEnabled(false);
            setStatus(st, L.t("보내는 중…", "Sending…"), true);
            new Thread(() -> {
                String r = Sender.test(getApplicationContext());
                runOnUiThread(() -> { b.setEnabled(true); setStatus(st, r, r.contains("✓") && !r.contains("✗")); });
            }).start();
        });
        card.addView(b);
        card.addView(st);
        body.addView(card);
    }

    private String clip() {
        ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        ClipData d = cm == null ? null : cm.getPrimaryClip();
        return d != null && d.getItemCount() > 0 && d.getItemAt(0).getText() != null ? d.getItemAt(0).getText().toString() : null;
    }

    // ── 조각 ──
    private void head(String num, String title, String deck) {
        TextView n = ui.tv(num, 56, Ui.RED, Ui.SERIF_B);
        n.setPadding(0, ui.dp(12), 0, 0);
        body.addView(n);
        body.addView(ui.masthead(title));
        body.addView(ui.deck(deck));
        body.addView(ui.rule(true));
    }

    private void stepItem(String mark, String text) {
        LinearLayout row = new LinearLayout(this);
        row.setPadding(0, ui.dp(8), 0, ui.dp(8));
        TextView m = ui.tv(mark, 18, Ui.RED, Ui.SERIF_B);
        row.addView(m, new LinearLayout.LayoutParams(ui.dp(32), ViewGroup.LayoutParams.WRAP_CONTENT));
        TextView t = ui.body(text);
        row.addView(t, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
        body.addView(row);
        View r = ui.rule(false);
        ((LinearLayout.LayoutParams) r.getLayoutParams()).setMargins(0, 0, 0, 0);
        body.addView(r);
    }

    private void point(String k, String v) {
        LinearLayout row = new LinearLayout(this);
        row.setPadding(0, ui.dp(6), 0, ui.dp(6));
        row.addView(ui.tv(k, 12, Ui.MUTED, Ui.SANS_M), new LinearLayout.LayoutParams(ui.dp(84), ViewGroup.LayoutParams.WRAP_CONTENT));
        row.addView(ui.tv(v, 14, Ui.INK, Ui.SANS), new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
        body.addView(row);
    }

    /** 세 칸짜리 흐름도: A → B → C */
    private void flow(String a, String b, String c) {
        LinearLayout card = ui.card();
        card.setGravity(Gravity.CENTER_HORIZONTAL);
        card.addView(box(a, false));
        card.addView(arrow());
        card.addView(box(b, true));
        card.addView(arrow());
        card.addView(box(c, false));
        body.addView(card);
    }

    private TextView box(String s, boolean accent) {
        TextView t = ui.tv(s, 15, accent ? Ui.RED : Ui.INK, accent ? Ui.SERIF_B : Ui.SANS_M);
        t.setGravity(Gravity.CENTER);
        t.setPadding(0, ui.dp(6), 0, ui.dp(6));
        return t;
    }

    private TextView arrow() {
        TextView t = ui.tv("↓", 18, Ui.MUTED, Ui.SANS);
        t.setGravity(Gravity.CENTER);
        return t;
    }

    /** 입력칸 모양 그림 */
    private void mock(String l1, String v1, String l2, String v2) {
        LinearLayout card = ui.card();
        card.addView(ui.label(l1));
        TextView a = ui.tv(v1, 14, Ui.INK, Ui.MONO);
        card.addView(a);
        card.addView(ui.label(l2));
        TextView c = ui.tv(v2, 14, Ui.OK, Ui.MONO);
        card.addView(c);
        body.addView(card);
    }

    private void note(String s) {
        TextView t = ui.small(s);
        t.setPadding(0, ui.dp(10), 0, ui.dp(4));
        body.addView(t);
    }

    private void open(String url) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (Exception ignored) { }
    }
}
