package id.pixelpet.nav;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.Typeface;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.CompoundButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.Switch;
import android.widget.TextView;

/** The few building blocks every screen of this app is made of. */
final class Ui {
    static final int GROUND = 0xff10122b, CARD = 0xff1c2046, LINE = 0xff30366e, TEXT = 0xfff6f3e6, SOFT = 0xffadb2d8, SUN = 0xffffd95a, LEAF = 0xff7be08a, CORAL = 0xffff8a7a, INK = 0xff1a1c38;
    final Context c;
    private final float density;

    Ui(Context c) { this.c = c; density = c.getResources().getDisplayMetrics().density; }

    int dp(float n) { return Math.round(n * density); }

    GradientDrawable shape(int color, float radius) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radius));
        return g;
    }
    Drawable press(Drawable under, float radius) { return new RippleDrawable(ColorStateList.valueOf(0x33ffffff), under, shape(0xffffffff, radius)); }

    LinearLayout column(ViewGroup in) { return box(in, LinearLayout.VERTICAL); }
    LinearLayout row(ViewGroup in) { LinearLayout l = box(in, LinearLayout.HORIZONTAL); l.setGravity(Gravity.CENTER_VERTICAL); return l; }
    private LinearLayout box(ViewGroup in, int way) {
        LinearLayout l = new LinearLayout(c);
        l.setOrientation(way);
        if (in != null) in.addView(l, new LinearLayout.LayoutParams(-1, -2));
        return l;
    }

    LinearLayout card(ViewGroup in) {
        LinearLayout l = column(in);
        l.setBackground(shape(CARD, 20));
        l.setPadding(dp(18), dp(16), dp(18), dp(16));
        gap(l, 12);
        return l;
    }

    <V extends View> V gap(V v, float top) { ((ViewGroup.MarginLayoutParams) v.getLayoutParams()).topMargin = dp(top); return v; }
    <V extends View> V grow(V v) { v.setLayoutParams(new LinearLayout.LayoutParams(0, -2, 1)); return v; }

    TextView text(ViewGroup in, String s, float size, int color) {
        TextView t = new TextView(c);
        t.setText(s);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setLineSpacing(0, 1.12f);
        in.addView(t, new LinearLayout.LayoutParams(-2, -2));
        return t;
    }
    /** The pixel face, for names and titles only. */
    TextView title(ViewGroup in, String s, float size, int color) {
        TextView t = text(in, s, size, color);
        t.setTypeface(Art.pixel);
        t.setLineSpacing(0, 1);
        return t;
    }
    /** Numbers: the pixel face makes a 5 look like an S. */
    TextView number(ViewGroup in, String s, float size, int color) { return bold(text(in, s, size, color)); }
    TextView bold(TextView t) { t.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL)); return t; }

    ImageView picture(ViewGroup in, String name, float size) {
        ImageView v = new ImageView(c);
        show(v, name);
        v.setScaleType(ImageView.ScaleType.FIT_CENTER);
        in.addView(v, new LinearLayout.LayoutParams(dp(size), dp(size)));
        return v;
    }
    /** Pixels stay sharp. */
    void show(ImageView v, String name) {
        Bitmap b = Art.get(c, name);
        BitmapDrawable d = new BitmapDrawable(c.getResources(), b);
        d.setFilterBitmap(false);
        v.setImageDrawable(d);
    }

    TextView chip(ViewGroup in, String s, int color) {
        TextView t = bold(text(in, s, 13, color));
        t.setBackground(shape(color & 0xffffff | 0x2a000000, 20));
        t.setPadding(dp(11), dp(5), dp(11), dp(5));
        ((LinearLayout.LayoutParams) t.getLayoutParams()).rightMargin = dp(8);
        return t;
    }

    TextView button(ViewGroup in, String s, boolean strong, Runnable go) {
        TextView t = bold(text(in, s, 15, strong ? INK : TEXT));
        t.setGravity(Gravity.CENTER);
        t.setBackground(press(shape(strong ? SUN : LINE, 24), 24));
        t.setPadding(dp(20), 0, dp(20), 0);
        t.setLayoutParams(new LinearLayout.LayoutParams(-1, dp(48)));
        t.setOnClickListener(v -> go.run());
        return t;
    }

    Switch toggle(ViewGroup in, String title, String about, boolean on, CompoundButton.OnCheckedChangeListener go) {
        LinearLayout r = row(in);
        r.setMinimumHeight(dp(56));
        LinearLayout words = grow(column(r));
        text(words, title, 16, TEXT);
        if (about != null) text(words, about, 13, SOFT);
        Switch w = new Switch(c);
        int[][] states = {{android.R.attr.state_checked}, {}};
        w.setThumbTintList(new ColorStateList(states, new int[]{SUN, SOFT}));
        w.setTrackTintList(new ColorStateList(states, new int[]{0xff8a7a40, LINE}));
        w.setChecked(on);
        w.setContentDescription(title);
        w.setOnCheckedChangeListener(go);
        r.addView(w);
        r.setOnClickListener(v -> w.toggle());
        r.setPadding(0, dp(6), 0, dp(6));
        return w;
    }

    /** A meter: how much of the rail is filled. */
    static final class Bar extends View {
        private final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private float part;
        private int color = LEAF;
        Bar(Context c) { super(c); }
        void set(float part, int color) { this.part = Math.max(0, Math.min(1, part)); this.color = color; invalidate(); }
        @Override protected void onDraw(android.graphics.Canvas c) {
            float h = getHeight(), r = h / 2;
            p.setColor(LINE);
            c.drawRoundRect(0, 0, getWidth(), h, r, r, p);
            p.setColor(color);
            if (part > 0) c.drawRoundRect(0, 0, Math.max(h, getWidth() * part), h, r, r, p);
        }
    }
    Bar bar(ViewGroup in) { Bar b = new Bar(c); in.addView(b, new LinearLayout.LayoutParams(-1, dp(10))); return b; }
}
