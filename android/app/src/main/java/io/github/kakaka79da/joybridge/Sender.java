package io.github.kakaka79da.joybridge;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * 알림 1건(이벤트)을 켜 둔 전달 방식(텔레그램 / 웹훅 / 서버)으로 보낸다.
 * 실패하면 방식별로 대기열(최대 200건)에 보관했다가 다음 성공 때 다시 보낸다.
 * 모든 결과는 최근 기록(50건)에 남긴다.
 */
final class Sender {
    static final String TG = "telegram", WH = "webhook", SV = "server";
    private static final int QUEUE_MAX = 200, LOG_MAX = 50;

    /** 전송 결과 */
    static final class R {
        final boolean ok, retry; final String info;
        R(boolean ok, boolean retry, String info) { this.ok = ok; this.retry = retry; this.info = info; }
    }

    private Sender() {}

    // ── 이벤트 ──
    static JSONObject event(Context c, String pkg, String sender, String text, long timeMs) {
        JSONObject e = new JSONObject();
        try {
            e.put("package", pkg);
            e.put("app_name", Prefs.label(c, pkg));
            e.put("source", Prefs.sourceOf(pkg));
            e.put("sender", sender);
            e.put("text", text);
            e.put("time", timeMs);
            e.put("quiet", Prefs.quietNow(c));
        } catch (Exception ignored) { }
        return e;
    }

    static boolean anyDestination(Context c) {
        return Prefs.b(c, "tg_on") || Prefs.b(c, "wh_on") || Prefs.b(c, "srv_on");
    }

    /** 켜진 모든 방식으로 전송 (백그라운드 스레드에서 호출) */
    static synchronized void dispatch(Context c, JSONObject ev) {
        for (String d : new String[]{TG, WH, SV}) {
            if (!enabled(c, d)) continue;
            R r = sendWithRetry(c, d, ev);
            log(c, ev, d, r);
            if (r.ok) flush(c, d);
            else if (r.retry) enqueue(c, d, ev);
        }
    }

    /** 테스트 버튼: 각 방식 결과를 문장으로 */
    static synchronized String test(Context c) {
        JSONObject ev = event(c, c.getPackageName(), "Joy Bridge",
                L.t("연결 테스트입니다. 이 메시지가 보이면 성공!", "Connection test. If you see this, it works!"),
                System.currentTimeMillis());
        StringBuilder sb = new StringBuilder();
        for (String d : new String[]{TG, WH, SV}) {
            if (!enabled(c, d)) continue;
            R r = send(c, d, ev);
            log(c, ev, d, r);
            if (r.ok) flush(c, d);
            sb.append(r.ok ? "✓ " : "✗ ").append(name(d)).append(" — ").append(r.info).append('\n');
        }
        return sb.length() == 0
                ? L.t("켜진 전달 방식이 없습니다. 01 단계에서 하나 이상 켜세요.", "No destination is on. Turn one on in step 01.")
                : sb.toString().trim();
    }

    static String name(String d) {
        switch (d) {
            case TG: return L.t("텔레그램", "Telegram");
            case WH: return L.t("웹훅", "Webhook");
            default: return L.t("서버", "Server");
        }
    }

    private static boolean enabled(Context c, String d) {
        switch (d) {
            case TG: return Prefs.b(c, "tg_on") && !Prefs.s(c, "tg_token").isEmpty() && !Prefs.s(c, "tg_chat").isEmpty();
            case WH: return Prefs.b(c, "wh_on") && !Prefs.s(c, "wh_url").isEmpty();
            default: return Prefs.b(c, "srv_on") && !Prefs.serverUrls(c).isEmpty();
        }
    }

    private static R sendWithRetry(Context c, String d, JSONObject ev) {
        int[] wait = {0, 2, 5};
        R r = null;
        for (int w : wait) {
            if (w > 0) try { Thread.sleep(w * 1000L); } catch (InterruptedException e) { break; }
            r = send(c, d, ev);
            if (r.ok || !r.retry) return r;
        }
        return r;
    }

    private static R send(Context c, String d, JSONObject ev) {
        try {
            switch (d) {
                case TG: return telegram(c, ev);
                case WH: return webhook(c, ev);
                default: return server(c, ev);
            }
        } catch (Exception e) {
            return new R(false, true, e.getClass().getSimpleName());
        }
    }

    // ── 1. 텔레그램 직접 ──
    private static R telegram(Context c, JSONObject ev) throws Exception {
        String head = "<b>" + esc(ev.optString("app_name")) + "</b>"
                + (ev.optString("sender").isEmpty() ? "" : " · " + esc(ev.optString("sender")));
        JSONObject body = new JSONObject();
        body.put("chat_id", Prefs.s(c, "tg_chat"));
        body.put("text", head + "\n" + esc(ev.optString("text")));
        body.put("parse_mode", "HTML");
        body.put("disable_web_page_preview", true);
        body.put("disable_notification", ev.optBoolean("quiet"));
        Http h = Http.post("https://api.telegram.org/bot" + Prefs.s(c, "tg_token") + "/sendMessage",
                body.toString(), "application/json", null);
        if (h.ok()) return new R(true, false, L.t("전송됨", "sent"));
        if (h.code == 401 || h.code == 404) return new R(false, false, L.t("봇 토큰이 틀렸습니다", "wrong bot token"));
        if (h.code == 400 || h.code == 403) return new R(false, false,
                L.t("chat ID가 틀렸거나 봇에게 먼저 말을 걸지 않았습니다", "wrong chat ID, or you haven't messaged the bot"));
        return new R(false, true, h.code < 0 ? L.t("인터넷 연결 안 됨", "no connection") : "HTTP " + h.code);
    }

    // ── 2. 웹훅 ──
    private static R webhook(Context c, JSONObject ev) throws Exception {
        String tpl = Prefs.s(c, "wh_body", Prefs.DEFAULT_WEBHOOK_BODY);
        String time = new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.ROOT).format(new Date(ev.optLong("time")));
        String body = tpl.replace("{{app_name}}", jstr(ev.optString("app_name")))
                .replace("{{package}}", jstr(ev.optString("package")))
                .replace("{{source}}", jstr(ev.optString("source")))
                .replace("{{sender}}", jstr(ev.optString("sender")))
                .replace("{{text}}", jstr(ev.optString("text")))
                .replace("{{time}}", jstr(time))
                .replace("{{quiet}}", String.valueOf(ev.optBoolean("quiet")));
        String ctype = "application/json";
        StringBuilder extra = new StringBuilder();
        for (String line : Prefs.s(c, "wh_headers").split("\n")) {
            int k = line.indexOf(':');
            if (k <= 0) continue;
            String name = line.substring(0, k).trim(), val = line.substring(k + 1).trim();
            if (name.equalsIgnoreCase("content-type")) ctype = val; else extra.append(name).append('\n').append(val).append('\n');
        }
        Http h = Http.post(Prefs.s(c, "wh_url"), body, ctype, extra.toString());
        if (h.ok()) return new R(true, false, "HTTP " + h.code);
        boolean retry = h.code < 0 || h.code == 408 || h.code == 429 || h.code >= 500;
        return new R(false, retry, h.code < 0 ? L.t("연결 안 됨", "no connection") : "HTTP " + h.code);
    }

    // ── 3. Joy Bridge 서버 (PiAssistant) ──
    private static R server(Context c, JSONObject ev) throws Exception {
        JSONObject p = new JSONObject();
        p.put("source", ev.optString("source"));
        p.put("app", ev.optString("package"));
        p.put("sender", ev.optString("sender").isEmpty() ? "(unknown)" : ev.optString("sender"));
        String src = ev.optString("source");
        p.put("title", "kakao".equals(src) ? "카카오톡" : "sms".equals(src) ? "문자" : ev.optString("app_name"));
        p.put("text", ev.optString("text"));
        if (!ev.optString("reply_ref").isEmpty()) p.put("reply_ref", ev.optString("reply_ref"));
        p.put("posted_at", new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.ROOT).format(new Date(ev.optLong("time"))));
        int last = -1;
        for (String u : Prefs.serverUrls(c)) {
            Http h = Http.post(u, p.toString(), "application/json", "X-Token\n" + Prefs.s(c, "srv_token") + "\n");
            if (h.ok()) return new R(true, false, L.t("전송됨 → ", "sent → ") + host(u));
            if (h.code == 401) return new R(false, false, L.t("토큰이 틀렸습니다 — 설정 코드를 다시 받으세요", "wrong token — get a new setup code"));
            if (h.code == 400) return new R(false, false, "HTTP 400");
            last = h.code;
        }
        return new R(false, true, last < 0 ? L.t("서버에 연결 안 됨 (같은 와이파이인지 확인)", "cannot reach server") : "HTTP " + last);
    }

    /** 텔레그램 chat ID 찾기 — 봇에게 보낸 가장 최근 1:1 메시지에서 */
    /** getMe — 성공하면 "@봇아이디", 실패하면 "ERR:이유" */
    static String botName(String token) {
        Http h = Http.get("https://api.telegram.org/bot" + token + "/getMe");
        if (h.code == 401 || h.code == 404) return "ERR:" + L.t("봇 토큰이 틀렸습니다.", "Wrong bot token.");
        if (!h.ok()) return "ERR:" + L.t("인터넷 연결을 확인하세요.", "Check your internet connection.");
        try { return "@" + new JSONObject(h.body).getJSONObject("result").getString("username"); }
        catch (Exception e) { return "ERR:" + L.t("봇 토큰이 틀렸습니다.", "Wrong bot token."); }
    }

    /**
     * 봇에게 온 1:1 대화를 최대 waitSec 초 동안 기다리며 찾는다 (long polling).
     * 사용자가 버튼을 먼저 누르고 그다음 텔레그램에서 '시작'을 눌러도 잡힌다.
     */
    static String findTelegramChat(String token, int waitSec) {
        String bot = botName(token);
        if (bot.startsWith("ERR:")) return bot;
        long end = System.currentTimeMillis() + waitSec * 1000L;
        do {
            Http h = Http.get("https://api.telegram.org/bot" + token + "/getUpdates?limit=50&timeout=8");
            if (h.code == 401 || h.code == 404) return "ERR:" + L.t("봇 토큰이 틀렸습니다.", "Wrong bot token.");
            if (h.code == 409) return "ERR:" + L.t(
                    "다른 프로그램(Hermes·OpenClaw·서버 등)이 이 봇의 메시지를 먼저 읽고 있어 찾을 수 없습니다. Joy Bridge 전용 봇을 새로 만들거나 chat ID를 직접 입력하세요.",
                    "Another program (e.g. Hermes, OpenClaw or a server) is reading this bot, so Joy Bridge can't see your message. Make a new bot just for Joy Bridge, or type the chat ID yourself.");
            if (h.ok()) {
                try {
                    JSONArray res = new JSONObject(h.body).getJSONArray("result");
                    for (int i = res.length() - 1; i >= 0; i--) {
                        JSONObject u = res.getJSONObject(i);
                        for (String f : new String[]{"message", "edited_message", "my_chat_member"}) {
                            JSONObject m = u.optJSONObject(f);
                            JSONObject chat = m == null ? null : m.optJSONObject("chat");
                            if (chat != null && "private".equals(chat.optString("type"))) return String.valueOf(chat.getLong("id"));
                        }
                    }
                } catch (Exception ignored) { }
            } else {
                try { Thread.sleep(1500); } catch (InterruptedException e) { break; }
            }
        } while (System.currentTimeMillis() < end);
        return "ERR:" + L.t("60초 안에 ‘시작’이 오지 않았습니다. 봇을 열고 ‘시작’(또는 ‘안녕’)을 보낸 뒤 다시 눌러 보세요.",
                "No START found within 60 seconds. Open your bot, tap START (or send ‘hi’), then try again.");
    }

    static String botLink(String bot) { return "https://t.me/" + bot.replace("@", "") + "?start=joybridge"; }

    // ── 대기열 ──
    private static void enqueue(Context c, String d, JSONObject ev) {
        try {
            JSONArray q = new JSONArray(Prefs.s(c, "queue", "[]"));
            q.put(new JSONObject().put("d", d).put("e", ev));
            while (q.length() > QUEUE_MAX) q.remove(0);
            Prefs.put(c, "queue", q.toString());
        } catch (Exception ignored) { }
    }

    private static void flush(Context c, String d) {
        try {
            JSONArray q = new JSONArray(Prefs.s(c, "queue", "[]"));
            if (q.length() == 0) return;
            JSONArray rest = new JSONArray();
            for (int i = 0; i < q.length(); i++) {
                JSONObject it = q.getJSONObject(i);
                if (!d.equals(it.getString("d"))) { rest.put(it); continue; }
                R r = send(c, d, it.getJSONObject("e"));
                if (!r.ok && r.retry) rest.put(it);
            }
            Prefs.put(c, "queue", rest.toString());
        } catch (Exception ignored) { }
    }

    static int queueSize(Context c) {
        try { return new JSONArray(Prefs.s(c, "queue", "[]")).length(); } catch (Exception e) { return 0; }
    }

    // ── 기록 ──
    private static void log(Context c, JSONObject ev, String d, R r) {
        try {
            JSONArray a = new JSONArray(Prefs.s(c, "log", "[]"));
            String txt = ev.optString("text");
            a.put(new JSONObject()
                    .put("t", System.currentTimeMillis()).put("app", ev.optString("app_name"))
                    .put("who", ev.optString("sender")).put("txt", txt.length() > 40 ? txt.substring(0, 40) + "…" : txt)
                    .put("d", d).put("ok", r.ok).put("info", r.info));
            while (a.length() > LOG_MAX) a.remove(0);
            Prefs.put(c, "log", a.toString());
            Prefs.put(c, "last", new SimpleDateFormat("MM-dd HH:mm", Locale.ROOT).format(new Date())
                    + "  " + name(d) + " " + (r.ok ? "✓" : "✗ " + r.info));
        } catch (Exception ignored) { }
    }

    /** 폰이 대신 보낸 답장 결과를 전송 기록에 남긴다 */
    static void logReply(Context c, String text, String err) {
        try {
            JSONObject ev = new JSONObject().put("app_name", "↩ " + L.t("답장", "Reply")).put("sender", "").put("text", text);
            log(c, ev, SV, new R(err == null, false, err == null ? L.t("답장 보냄", "reply sent") : err));
        } catch (Exception ignored) { }
    }

    static String logText(Context c) {
        try {
            JSONArray a = new JSONArray(Prefs.s(c, "log", "[]"));
            if (a.length() == 0) return L.t("아직 기록이 없습니다.", "No records yet.");
            SimpleDateFormat f = new SimpleDateFormat("MM-dd HH:mm", Locale.ROOT);
            StringBuilder sb = new StringBuilder();
            for (int i = a.length() - 1; i >= 0; i--) {
                JSONObject o = a.getJSONObject(i);
                sb.append(o.getBoolean("ok") ? "✓ " : "✗ ").append(f.format(new Date(o.getLong("t"))))
                        .append("  ").append(name(o.getString("d"))).append('\n')
                        .append("   ").append(o.getString("app"));
                if (!o.getString("who").isEmpty()) sb.append(" · ").append(o.getString("who"));
                sb.append('\n').append("   ").append(o.getString("txt"));
                if (!o.getBoolean("ok")) sb.append('\n').append("   → ").append(o.getString("info"));
                sb.append("\n\n");
            }
            return sb.toString().trim();
        } catch (Exception e) { return ""; }
    }

    // ── 도우미 ──
    static String esc(String s) {
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;");
    }

    /** JSON 문자열 안에 안전하게 넣을 수 있도록 (따옴표 없이) */
    static String jstr(String s) {
        String q = JSONObject.quote(s == null ? "" : s);
        return q.substring(1, q.length() - 1);
    }

    private static String host(String u) {
        try { return new URL(u).getHost(); } catch (Exception e) { return u; }
    }

    /** 아주 작은 HTTP 도우미 */
    static final class Http {
        int code = -1; String body = "";
        boolean ok() { return code >= 200 && code < 300; }

        static Http get(String url) { return call("GET", url, null, null, null); }
        static Http get(String url, String headers) { return call("GET", url, null, null, headers); }
        static Http post(String url, String body, String ctype, String headers) { return call("POST", url, body, ctype, headers); }

        private static Http call(String method, String url, String body, String ctype, String headers) {
            Http h = new Http();
            HttpURLConnection con = null;
            try {
                con = (HttpURLConnection) new URL(url).openConnection();
                con.setConnectTimeout(7000);
                con.setReadTimeout(12000);
                con.setRequestMethod(method);
                if (headers != null) {
                    String[] kv = headers.split("\n");
                    for (int i = 0; i + 1 < kv.length; i += 2) con.setRequestProperty(kv[i], kv[i + 1]);
                }
                if (body != null) {
                    con.setDoOutput(true);
                    con.setRequestProperty("Content-Type", ctype + (ctype.contains("charset") ? "" : "; charset=utf-8"));
                    try (OutputStream os = con.getOutputStream()) { os.write(body.getBytes(StandardCharsets.UTF_8)); }
                }
                h.code = con.getResponseCode();
                try (InputStream is = h.code < 400 ? con.getInputStream() : con.getErrorStream()) {
                    if (is != null) {
                        ByteArrayOutputStream bo = new ByteArrayOutputStream();
                        byte[] buf = new byte[4096]; int n;
                        while ((n = is.read(buf)) > 0 && bo.size() < 200_000) bo.write(buf, 0, n);
                        h.body = bo.toString("UTF-8");
                    }
                }
            } catch (Exception e) {
                h.code = -1;
            } finally {
                if (con != null) con.disconnect();
            }
            return h;
        }
    }
}
