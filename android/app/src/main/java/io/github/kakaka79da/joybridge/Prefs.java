package io.github.kakaka79da.joybridge;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.util.Base64;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Calendar;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/** 설정 저장소. 모든 값은 이 앱 전용 저장소에만 있고 백업(allowBackup)도 꺼 두었다. */
final class Prefs {
    static final String NAME = "joybridge";

    /** 자주 쓰는 앱 (패키지 → 표시 이름) */
    static final Map<String, String> PRESETS = new LinkedHashMap<>();
    static {
        PRESETS.put("com.kakao.talk", "카카오톡 KakaoTalk");
        PRESETS.put("com.samsung.android.messaging", "삼성 메시지 Samsung Messages");
        PRESETS.put("com.google.android.apps.messaging", "Google 메시지 Messages");
        PRESETS.put("org.telegram.messenger", "텔레그램 Telegram");
        PRESETS.put("jp.naver.line.android", "라인 LINE");
        PRESETS.put("com.whatsapp", "WhatsApp");
        PRESETS.put("com.Slack", "Slack");
        PRESETS.put("com.microsoft.teams", "Teams");
        PRESETS.put("com.nhn.android.band", "밴드 BAND");
        PRESETS.put("com.google.android.gm", "Gmail");
    }
    static final Set<String> SMS_APPS = new HashSet<>(Arrays.asList(
            "com.samsung.android.messaging", "com.google.android.apps.messaging"));
    static final Set<String> DEFAULT_ON = new HashSet<>(Arrays.asList(
            "com.kakao.talk", "com.samsung.android.messaging", "com.google.android.apps.messaging"));

    static final String DEFAULT_WEBHOOK_BODY =
            "{\n  \"app\": \"{{app_name}}\",\n  \"package\": \"{{package}}\",\n"
            + "  \"sender\": \"{{sender}}\",\n  \"text\": \"{{text}}\",\n  \"time\": \"{{time}}\"\n}";

    private Prefs() {}

    static SharedPreferences p(Context c) { return c.getSharedPreferences(NAME, Context.MODE_PRIVATE); }
    static String s(Context c, String k) { return p(c).getString(k, ""); }
    static String s(Context c, String k, String def) { return p(c).getString(k, def); }
    static boolean b(Context c, String k) { return p(c).getBoolean(k, false); }
    static int i(Context c, String k, int def) { return p(c).getInt(k, def); }
    static void put(Context c, String k, String v) { p(c).edit().putString(k, v == null ? "" : v.trim()).apply(); }
    static void put(Context c, String k, boolean v) { p(c).edit().putBoolean(k, v).apply(); }
    static void put(Context c, String k, int v) { p(c).edit().putInt(k, v).apply(); }

    // ── 앱 선택 ──
    static Set<String> apps(Context c) {
        Set<String> s = p(c).getStringSet("apps", null);
        return s == null ? new HashSet<>(DEFAULT_ON) : new HashSet<>(s);
    }
    static void setApps(Context c, Set<String> s) { p(c).edit().putStringSet("apps", new HashSet<>(s)).apply(); }

    static String label(Context c, String pkg) {
        if (PRESETS.containsKey(pkg)) {
            String v = PRESETS.get(pkg);
            String[] two = v.split(" ", 2);
            return L.ko() || two.length < 2 ? two[0] : two[1];
        }
        try {
            PackageManager pm = c.getPackageManager();
            return pm.getApplicationLabel(pm.getApplicationInfo(pkg, 0)).toString();
        } catch (Exception e) { return pkg; }
    }

    static String sourceOf(String pkg) {
        if ("com.kakao.talk".equals(pkg)) return "kakao";
        if (SMS_APPS.contains(pkg)) return "sms";
        return "app";
    }

    // ── 단어 규칙 ──
    static List<String> words(Context c, String key, String def) {
        List<String> out = new ArrayList<>();
        for (String w : s(c, key, def).split(",")) if (!w.trim().isEmpty()) out.add(w.trim().toLowerCase(Locale.ROOT));
        return out;
    }
    static List<String> excludeWords(Context c) { return words(c, "exclude", "인증번호,(광고),verification code"); }
    static List<String> includeWords(Context c) { return words(c, "include", ""); }

    // ── 조용한 시간 ──
    static boolean quietNow(Context c) {
        if (!b(c, "quiet_on")) return false;
        int st = i(c, "quiet_start", 23), en = i(c, "quiet_end", 7);
        int h = Calendar.getInstance().get(Calendar.HOUR_OF_DAY);
        if (st == en) return false;
        return st < en ? (h >= st && h < en) : (h >= st || h < en);
    }

    // ── 서버 설정 코드 (JOYBRIDGE1: / 이전 PIBRIDGE1: 둘 다 허용) ──
    /** 성공하면 null, 실패하면 오류 문장 */
    static String applySetupCode(Context c, String raw) {
        if (raw == null || raw.trim().isEmpty()) return L.t("클립보드가 비어 있습니다.", "Clipboard is empty.");
        String s = raw.trim();
        int i = s.indexOf("JOYBRIDGE1:");
        int skip = 11;
        if (i < 0) { i = s.indexOf("PIBRIDGE1:"); skip = 10; }
        if (i < 0) return L.t("설정 코드가 아닙니다. 'JOYBRIDGE1:'로 시작하는 코드를 복사하세요.",
                "Not a setup code. Copy the code starting with 'JOYBRIDGE1:'.");
        s = s.substring(i + skip).split("\\s")[0];
        try {
            byte[] json = Base64.decode(s, Base64.URL_SAFE | Base64.NO_PADDING | Base64.NO_WRAP);
            JSONObject o = new JSONObject(new String(json, "UTF-8"));
            JSONArray u = o.getJSONArray("u");
            StringBuilder sb = new StringBuilder();
            for (int k = 0; k < u.length(); k++) sb.append(u.getString(k)).append('\n');
            put(c, "srv_urls", sb.toString());
            put(c, "srv_token", o.getString("t"));
            put(c, "srv_on", true);
            return null;
        } catch (Exception e) {
            return L.t("설정 코드를 읽지 못했습니다 (일부만 복사됐을 수 있음).", "Could not read the setup code.");
        }
    }

    static List<String> serverUrls(Context c) {
        List<String> out = new ArrayList<>();
        for (String u : s(c, "srv_urls").split("\n")) if (!u.trim().isEmpty()) out.add(u.trim());
        return out;
    }

    // ── 내보내기 / 가져오기 ──
    static String export(Context c) {
        JSONObject o = new JSONObject();
        try {
            for (Map.Entry<String, ?> e : p(c).getAll().entrySet()) {
                String k = e.getKey();
                if (k.equals("queue") || k.equals("log")) continue;   // 기록·대기열은 제외
                Object v = e.getValue();
                o.put(k, v instanceof Set ? new JSONArray((Set<?>) v) : v);
            }
            o.put("_joybridge", 1);
        } catch (Exception ignored) { }
        return o.toString();
    }

    static String importJson(Context c, String raw) {
        try {
            JSONObject o = new JSONObject(raw.trim());
            if (!o.has("_joybridge")) return L.t("Joy Bridge 설정이 아닙니다.", "Not a Joy Bridge settings file.");
            SharedPreferences.Editor ed = p(c).edit();
            Iterator<String> it = o.keys();
            while (it.hasNext()) {
                String k = it.next();
                if (k.startsWith("_")) continue;
                Object v = o.get(k);
                if (v instanceof Boolean) ed.putBoolean(k, (Boolean) v);
                else if (v instanceof Integer) ed.putInt(k, (Integer) v);
                else if (v instanceof JSONArray) {
                    Set<String> set = new HashSet<>();
                    JSONArray a = (JSONArray) v;
                    for (int i = 0; i < a.length(); i++) set.add(a.getString(i));
                    ed.putStringSet(k, set);
                } else ed.putString(k, String.valueOf(v));
            }
            ed.apply();
            return null;
        } catch (Exception e) {
            return L.t("설정을 읽지 못했습니다.", "Could not read settings.");
        }
    }
}
