package io.github.kakaka79da.joybridge;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** 알림을 보낼 앱 고르기 — 설정 화면과 튜토리얼이 함께 쓴다. */
final class AppPicker {
    private AppPicker() {}

    static void show(Activity a, Runnable after) {
        PackageManager pm = a.getPackageManager();
        Intent launcher = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        Set<String> seen = new HashSet<>();
        List<String[]> rows = new ArrayList<>();
        for (Map.Entry<String, String> e : Prefs.PRESETS.entrySet()) {
            rows.add(new String[]{"★ " + Prefs.label(a, e.getKey()), e.getKey()});
            seen.add(e.getKey());
        }
        List<String[]> others = new ArrayList<>();
        for (ResolveInfo ri : pm.queryIntentActivities(launcher, 0)) {
            String pkg = ri.activityInfo.packageName;
            if (seen.add(pkg) && !pkg.equals(a.getPackageName())) others.add(new String[]{ri.loadLabel(pm).toString(), pkg});
        }
        Collections.sort(others, (x, y) -> x[0].compareToIgnoreCase(y[0]));
        rows.addAll(others);
        Set<String> on = Prefs.apps(a);
        String[] labels = new String[rows.size()];
        boolean[] checked = new boolean[rows.size()];
        for (int i = 0; i < rows.size(); i++) { labels[i] = rows.get(i)[0]; checked[i] = on.contains(rows.get(i)[1]); }
        new AlertDialog.Builder(a)
                .setTitle(L.t("알림을 보낼 앱  (★ 자주 쓰는 앱)", "Apps to forward  (★ popular)"))
                .setMultiChoiceItems(labels, checked, (d, w, isOn) -> checked[w] = isOn)
                .setPositiveButton("OK", (d, w) -> {
                    Set<String> sel = new HashSet<>();
                    for (int i = 0; i < rows.size(); i++) if (checked[i]) sel.add(rows.get(i)[1]);
                    Prefs.setApps(a, sel);
                    after.run();
                })
                .setNegativeButton(L.t("취소", "Cancel"), null).show();
    }
}
