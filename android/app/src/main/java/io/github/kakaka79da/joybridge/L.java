package io.github.kakaka79da.joybridge;

import java.util.Locale;

/** 한국어/영어 — 휴대폰 언어가 한국어면 한국어, 아니면 영어. */
final class L {
    private L() {}

    static boolean ko() {
        return "ko".equals(Locale.getDefault().getLanguage());
    }

    static String t(String ko, String en) {
        return ko() ? ko : en;
    }
}
