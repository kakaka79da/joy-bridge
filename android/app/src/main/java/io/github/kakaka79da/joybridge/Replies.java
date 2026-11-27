package io.github.kakaka79da.joybridge;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * 서버에서 '승인된 답장'을 가져와 보낸다 (알림 접근 서비스가 30초마다 부름).
 * 서버에는 확인 코드를 통과한 답장만 있다 — 이 앱이 스스로 답장을 만들지 않는다.
 */
final class Replies {
    private Replies() {}

    static boolean enabled(Context c) {
        return Prefs.b(c, "srv_on") && Prefs.p(c).getBoolean("srv_reply", true) && !Prefs.serverUrls(c).isEmpty();
    }

    static synchronized void poll(Context c) {
        if (!enabled(c)) return;
        String hdr = "X-Token\n" + Prefs.s(c, "srv_token") + "\n";
        for (String u : Prefs.serverUrls(c)) {
            String base = u.replaceAll("/notify/?$", "");
            Sender.Http h = Sender.Http.get(base + "/replies", hdr);
            if (h.code == 401 || h.code == 404) return;     // 토큰 틀림 · 답장 기능 없는 옛 서버
            if (!h.ok()) continue;                           // 다음 주소 (집 / Tailscale)
            try {
                JSONArray jobs = new JSONObject(h.body).optJSONArray("jobs");
                if (jobs == null) return;
                for (int i = 0; i < jobs.length(); i++) {
                    JSONObject j = jobs.getJSONObject(i);
                    String text = j.optString("text");
                    String err = text.isEmpty() ? "send_failed" : ReplyStore.send(c, j.optString("ref"), text);
                    JSONObject res = new JSONObject().put("ok", err == null).put("error", err == null ? "" : err);
                    Sender.Http.post(base + "/replies/" + j.optLong("id"), res.toString(), "application/json", hdr);
                    Sender.logReply(c, text, err);
                }
            } catch (Exception ignored) { }
            return;
        }
    }
}
