package io.github.kakaka79da.joybridge;

import android.app.Notification;
import android.os.Bundle;
import android.os.Parcelable;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

import org.json.JSONObject;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 고른 앱의 알림만 읽어 전달한다. 고르지 않은 앱의 알림은 내용을 보지 않고 바로 버린다.
 */
public class ForwarderService extends NotificationListenerService {

    private final ExecutorService worker = Executors.newSingleThreadExecutor();

    /** 같은 알림이 반복 갱신돼도 10분 안에는 한 번만 */
    private static final long DEDUP_MS = 10 * 60 * 1000L;
    private final Map<String, Long> recent = new LinkedHashMap<String, Long>(64, 0.75f, true) {
        @Override protected boolean removeEldestEntry(Map.Entry<String, Long> e) { return size() > 300; }
    };

    /** 30초마다 서버에서 승인된 답장을 가져와 보낸다 (서버 연결 + '답장 보내기'가 켜졌을 때만) */
    private static final long POLL_MS = 30_000L;
    private final android.os.Handler handler = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            if (Replies.enabled(ForwarderService.this)) worker.submit(() -> Replies.poll(getApplicationContext()));
            handler.postDelayed(this, POLL_MS);
        }
    };

    @Override
    public void onCreate() {
        super.onCreate();
        L.init(this);
    }

    @Override
    public void onListenerConnected() {
        super.onListenerConnected();
        handler.removeCallbacks(tick);
        handler.postDelayed(tick, 5_000L);
    }

    @Override
    public void onListenerDisconnected() {
        handler.removeCallbacks(tick);
        super.onListenerDisconnected();
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn) {
        String pkg = sbn.getPackageName();
        if (pkg == null || pkg.equals(getPackageName())) return;
        if (!Prefs.apps(this).contains(pkg)) return;                 // 고르지 않은 앱
        if (!Prefs.b(this, "enabled_master") && Prefs.p(this).contains("enabled_master")) return; // 전체 일시정지
        if (!Sender.anyDestination(this)) return;
        if (sbn.isOngoing()) return;                                  // 음악·다운로드 같은 진행 중 알림

        Notification n = sbn.getNotification();
        if (n == null || (n.flags & Notification.FLAG_GROUP_SUMMARY) != 0) return;

        Bundle e = n.extras;
        String title = str(e.getCharSequence(Notification.EXTRA_TITLE));
        String room = str(e.getCharSequence(Notification.EXTRA_CONVERSATION_TITLE));
        String text = latestMessage(e);
        if (text.isEmpty()) text = str(e.getCharSequence(Notification.EXTRA_BIG_TEXT));
        if (text.isEmpty()) text = str(e.getCharSequence(Notification.EXTRA_TEXT));
        if (text.isEmpty()) return;
        if (ReplyStore.isEcho(pkg, text)) return;                  // 방금 이 앱이 보낸 답장

        String lower = (title + " " + text).toLowerCase(Locale.ROOT);
        for (String w : Prefs.excludeWords(this)) if (lower.contains(w)) return;
        List<String> inc = Prefs.includeWords(this);
        if (!inc.isEmpty()) {
            boolean hit = false;
            for (String w : inc) if (lower.contains(w)) { hit = true; break; }
            if (!hit) return;
        }

        String sender = (!room.isEmpty() && !room.equals(title)) ? room + " / " + title : title;
        String key = pkg + "|" + sender + "|" + text;
        long now = System.currentTimeMillis();
        synchronized (recent) {
            Long prev = recent.get(key);
            if (prev != null && now - prev < DEDUP_MS) return;
            recent.put(key, now);
        }

        JSONObject ev = Sender.event(this, pkg, sender, text, sbn.getPostTime());
        String ref = ReplyStore.put(pkg, n);                       // 답장 칸이 있으면 번호를 붙여 서버로
        if (ref != null) try { ev.put("reply_ref", ref); } catch (Exception ignored) { }
        worker.submit(() -> Sender.dispatch(getApplicationContext(), ev));
    }

    /** 메신저(MessagingStyle) 알림이면 가장 최근 메시지 */
    private static String latestMessage(Bundle e) {
        Parcelable[] msgs = e.getParcelableArray(Notification.EXTRA_MESSAGES);
        if (msgs == null || msgs.length == 0) return "";
        Parcelable last = msgs[msgs.length - 1];
        return last instanceof Bundle ? str(((Bundle) last).getCharSequence("text")) : "";
    }

    private static String str(CharSequence cs) { return cs == null ? "" : cs.toString().trim(); }

    @Override
    public void onDestroy() {
        handler.removeCallbacks(tick);
        worker.shutdown();
        super.onDestroy();
    }
}
