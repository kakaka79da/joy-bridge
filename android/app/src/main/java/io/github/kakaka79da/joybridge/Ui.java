package io.github.kakaka79da.joybridge;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.Switch;
import android.widget.TextView;

/**
 * 디자인 — 과학 잡지 지면 느낌.
 * 종이색 바탕, 잉크 검정, 강조색은 진한 빨강 하나, 가는 구분선, 세리프 제목.
 */
final class Ui {
    static final int PAPER = 0xFFF7F3EA, INK = 0xFF161616, RED = 0xFFB5121B,
            MUTED = 0xFF6B6459, RULE = 0xFFD8D0C2, CARD = 0xFFFFFDF8, OK = 0xFF2E6B3A;

    static final Typeface SERIF = Typeface.create(Typeface.SERIF, Typeface.NORMAL);
    static final Typeface SERIF_B = Typeface.create(Typeface.SERIF, Typeface.BOLD);
    static final Typeface SERIF_I = Typeface.create(Typeface.SERIF, Typeface.ITALIC);
    static final Typeface SANS = Typeface.create("sans-serif", Typeface.NORMAL);
    static final Typeface SANS_M = Typeface.create("sans-serif-medium", Typeface.NORMAL);
    static final Typeface MONO = Typeface.MONOSPACE;

    private final Context c;
    Ui(Context c) { this.c = c; }

    int dp(float v) { return Math.round(v * c.getResources().getDisplayMetrics().density); }

    LinearLayout column(int padH, int padV) {
        LinearLayout l = new LinearLayout(c);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(padH), dp(padV), dp(padH), dp(padV));
        return l;
    }

    /** 작은 빨간 대문자 머리표 — "01 · DESTINATION" */
    TextView kicker(String s) {
        TextView t = tv(s.toUpperCase(), 11, RED, SANS_M);
        t.setLetterSpacing(0.14f);
        t.setPadding(0, dp(26), 0, dp(2));
        return t;
    }

    TextView masthead(String s) {
        TextView t = tv(s, 30, INK, SERIF_B);
        t.setLineSpacing(0, 1.05f);
        return t;
    }

    TextView h2(String s) {
        TextView t = tv(s, 22, INK, SERIF_B);
        t.setPadding(0, dp(2), 0, dp(6));
        return t;
    }

    TextView h3(String s) {
        TextView t = tv(s, 16, INK, SERIF_B);
        t.setPadding(0, dp(4), 0, dp(2));
        return t;
    }

    /** 기사 부제 같은 이탤릭 한 줄 */
    TextView deck(String s) {
        TextView t = tv(s, 15, MUTED, SERIF_I);
        t.setLineSpacing(0, 1.25f);
        t.setPadding(0, dp(6), 0, dp(4));
        return t;
    }

    TextView body(String s) {
        TextView t = tv(s, 14, INK, SANS);
        t.setLineSpacing(0, 1.3f);
        t.setPadding(0, dp(2), 0, dp(6));
        return t;
    }

    TextView small(String s) {
        TextView t = tv(s, 12, MUTED, SANS);
        t.setLineSpacing(0, 1.25f);
        t.setPadding(0, dp(2), 0, dp(4));
        return t;
    }

    TextView label(String s) {
        TextView t = tv(s, 12, MUTED, SANS_M);
        t.setLetterSpacing(0.04f);
        t.setPadding(0, dp(12), 0, dp(2));
        return t;
    }

    View rule(boolean thick) {
        View v = new View(c);
        v.setBackgroundColor(thick ? INK : RULE);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, thick ? dp(2) : 1);
        lp.setMargins(0, dp(thick ? 10 : 8), 0, dp(thick ? 4 : 8));
        v.setLayoutParams(lp);
        return v;
    }

    /** 가는 테두리 상자 */
    LinearLayout card() {
        LinearLayout l = column(14, 12);
        GradientDrawable g = new GradientDrawable();
        g.setColor(CARD);
        g.setStroke(1, RULE);
        g.setCornerRadius(dp(2));
        l.setBackground(g);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.setMargins(0, dp(6), 0, dp(6));
        l.setLayoutParams(lp);
        return l;
    }

    Button primary(String s, View.OnClickListener l) { return button(s, RED, Color.WHITE, RED, l); }
    Button ghost(String s, View.OnClickListener l) { return button(s, Color.TRANSPARENT, INK, INK, l); }

    private Button button(String s, int bg, int fg, int stroke, View.OnClickListener l) {
        Button b = new Button(c);
        b.setText(s);
        b.setAllCaps(false);
        b.setTextColor(fg);
        b.setTextSize(14);
        b.setTypeface(SANS_M);
        b.setStateListAnimator(null);
        GradientDrawable g = new GradientDrawable();
        g.setColor(bg);
        g.setStroke(dp(1), stroke);
        g.setCornerRadius(dp(2));
        b.setBackground(g);
        b.setPadding(dp(14), dp(10), dp(14), dp(10));
        b.setOnClickListener(l);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.setMargins(0, dp(5), 0, dp(5));
        b.setLayoutParams(lp);
        return b;
    }

    EditText input(String hint, boolean secret, boolean multi, boolean mono) {
        EditText e = new EditText(c);
        e.setHint(hint);
        e.setTextSize(14);
        e.setTextColor(INK);
        e.setHintTextColor(0xFFA39C90);
        e.setTypeface(mono ? MONO : SANS);
        int type = InputType.TYPE_CLASS_TEXT;
        if (secret) type |= InputType.TYPE_TEXT_VARIATION_PASSWORD;
        if (multi) type |= InputType.TYPE_TEXT_FLAG_MULTI_LINE;
        else e.setSingleLine(true);
        e.setInputType(type);
        if (multi) { e.setMinLines(3); e.setGravity(Gravity.TOP); }
        GradientDrawable g = new GradientDrawable();
        g.setColor(Color.WHITE);
        g.setStroke(1, RULE);
        g.setCornerRadius(dp(2));
        e.setBackground(g);
        e.setPadding(dp(10), dp(9), dp(10), dp(9));
        return e;
    }

    Switch toggle(String s) {
        Switch w = new Switch(c);
        w.setText(s);
        w.setTextSize(16);
        w.setTypeface(SERIF_B);
        w.setTextColor(INK);
        int[][] st = {{android.R.attr.state_checked}, {}};
        w.setThumbTintList(new ColorStateList(st, new int[]{RED, 0xFFBDB6AA}));
        w.setTrackTintList(new ColorStateList(st, new int[]{0x66B5121B, 0x33161616}));
        w.setPadding(0, dp(2), 0, dp(2));
        return w;
    }

    CheckBox check(String s) {
        CheckBox b = new CheckBox(c);
        b.setText(s);
        b.setTextColor(INK);
        b.setTextSize(14);
        b.setButtonTintList(ColorStateList.valueOf(RED));
        return b;
    }

    TextView tv(String s, float sp, int color, Typeface tf) {
        TextView t = new TextView(c);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        t.setTypeface(tf);
        return t;
    }
}
