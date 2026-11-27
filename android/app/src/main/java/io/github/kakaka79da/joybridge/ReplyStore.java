package io.github.kakaka79da.joybridge;

import android.app.Notification;
import android.app.PendingIntent;
import android.app.RemoteInput;
import android.content.Context;
import android.content.Intent;
import android.os.Bundle;

import java.security.SecureRandom;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 알림의 '답장' 칸 보관소.
 * 카톡·문자·슬랙 등 알림에 붙은 답장 칸(RemoteInput)을 기억해 두었다가,
 * 서버에서 사용자가 확인 코드로 승인한 답장이 오면 그 칸으로 보낸다.
 * 메모리에만 둔다 (앱이 다시 시작되면 사라짐 — 오래된 알림에 엉뚱하게 보내지 않게).
 */
final class ReplyStore {
    private ReplyStore() {}

    private static final class Slot {
        final String pkg; final Notification.Action action;
        Slot(String pkg, Notification.Action action) { this.pkg = pkg; this.action = action; }
    }

    private static final SecureRandom RND = new SecureRandom();
    private static final Map<String, Slot> refs = new LinkedHashMap<String, Slot>(64, 0.75f, false) {
        @Override protected boolean removeEldestEntry(Map.Entry<String, Slot> e) { return size() > 300; }
    };
    private static final Map<String, Long> echo = new HashMap<>();
    private static final long ECHO_MS = 3 * 60 * 1000L;

    /** 답장 칸이 있으면 번호를 만들어 기억하고 돌려준다. 없으면 null. */
    static synchronized String put(String pkg, Notification n) {
        Notification.Action a = find(n);
        if (a == null) return null;
        String ref = Long.toHexString(RND.nextLong() & 0xFFFFFFFFFFFFL);
        refs.put(ref, new Slot(pkg, a));
        return ref;
    }

    private static Notification.Action find(Notification n) {
        if (n.actions != null) for (Notification.Action a : n.actions) if (hasInput(a)) return a;
        try {
            for (Notification.Action a : new Notification.WearableExtender(n).getActions()) if (hasInput(a)) return a;
        } catch (Exception ignored) { }
        return null;
    }

    private static boolean hasInput(Notification.Action a) {
        RemoteInput[] in = a.getRemoteInputs();
        return in != null && in.length > 0 && a.actionIntent != null;
    }

    /** 답장 보내기. 성공하면 null, 실패하면 이유 코드 (서버가 사람 말로 바꿔 알려 줌). */
    static String send(Context c, String ref, String text) {
        Slot e;
        synchronized (ReplyStore.class) { e = refs.get(ref); }
        if (e == null) return "app_restarted";
        RemoteInput[] ins = e.action.getRemoteInputs();
        Intent fill = new Intent();
        Bundle b = new Bundle();
        for (RemoteInput ri : ins) b.putCharSequence(ri.getResultKey(), text);
        RemoteInput.addResultsToIntent(ins, fill, b);
        try {
            e.action.actionIntent.send(c, 0, fill);
        } catch (PendingIntent.CanceledException ex) {
            return "gone";
        } catch (Exception ex) {
            return "send_failed";
        }
        synchronized (ReplyStore.class) { echo.put(e.pkg + "|" + text.trim(), System.currentTimeMillis()); }
        return null;
    }

    /** 방금 내가 보낸 답장이 알림으로 다시 떠도 전달하지 않는다. */
    static synchronized boolean isEcho(String pkg, String text) {
        Long t = echo.get(pkg + "|" + text.trim());
        return t != null && System.currentTimeMillis() - t < ECHO_MS;
    }
}
