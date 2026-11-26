package io.github.kakaka79da.joybridge;

import android.content.Context;

import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.zip.CRC32;

/**
 * 다국어 — 코드에는 L.t("한국어", "English") 로 쓰고,
 * 실제 문장은 res/values-xx/i18n_strings.xml (키 = "t_" + CRC32(영어)) 에서 휴대폰 언어에 맞춰 찾는다.
 * 번역 원본: android/i18n/*.txt → python3 i18n/build_strings.py
 */
final class L {
    private L() {}
    private static Context app;
    private static final Map<String, Integer> ids = new HashMap<>();

    static void init(Context c) { if (app == null) app = c.getApplicationContext(); }

    static Locale locale() {
        return app != null ? app.getResources().getConfiguration().getLocales().get(0) : Locale.getDefault();
    }

    static boolean ko() { return "ko".equals(locale().getLanguage()); }

    static String t(String ko, String en) {
        if (app != null && !en.isEmpty()) {
            Integer id;
            synchronized (ids) {
                id = ids.get(en);
                if (id == null) {
                    CRC32 crc = new CRC32();
                    crc.update(en.getBytes(StandardCharsets.UTF_8));
                    id = app.getResources().getIdentifier(String.format(Locale.ROOT, "t_%08x", crc.getValue()),
                            "string", app.getPackageName());
                    ids.put(en, id);
                }
            }
            if (id != 0) return app.getString(id);
        }
        return ko() ? ko : en;
    }
}
