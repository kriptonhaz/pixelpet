package id.pixelpet.nav;

import android.app.Dialog;
import android.content.Context;
import android.graphics.PorterDuff;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.GridView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.List;
import java.util.Locale;

/** Pixiary: every wild monster and every pet form, found or not, and the pets of the past. */
final class Dex {
    private static final int MONSTERS = 0, PETS = 1, PAST = 2, SHADOW = 0xff353c78;
    /** Follows Wild.elements in the band app: when each element turns up more often. */
    private static final String[] WHEN = {"Can show up at any time.", "More often on sunny or rainy days.", "Loves hot days.", "More often in rain, storms or snow.",
            "More often on cloudy or hot days.", "More often at night and in fog.", "More often by day, above all when it is sunny.", "Very rare. Better odds in a storm."};
    /** Follows Pet.adultOf and Pet.gain: how to get each form. */
    private static final String[] HOW = {"Hatches from an egg.", "Reach level 10.", "An adult that played a lot of games.", "An adult that walked a lot and won battles.",
            "An adult that was often neglected.", "An adult raised on rainy days.", "An adult raised on hot days.", "An adult that was never ill or neglected. Takes some luck too.",
            "Reach level 40 with 50 wins.", "An adult that hatched after dark."};
    private final Context c;
    private final Ui ui;
    final LinearLayout view;
    private final TextView count, note;
    private final Ui.Bar bar;
    private final TextView[] tabs = new TextView[3];
    private final GridView grid;
    private final ScrollView pastScroll;
    private final LinearLayout past;
    private int tab;
    private String wild = "", forms = "";

    Dex(Ui ui) {
        this.ui = ui;
        c = ui.c;
        view = ui.column(null);
        view.setPadding(ui.dp(20), 0, ui.dp(20), 0);
        LinearLayout head = ui.row(view);
        ui.gap(head, 12);
        ui.grow(ui.title(head, "Pixiary", 32, Ui.TEXT));
        count = ui.number(head, "", 20, Ui.SUN);
        note = ui.text(view, "", 14, Ui.SOFT);
        bar = ui.gap(ui.bar(view), 10);
        LinearLayout pick = ui.row(view);
        ui.gap(pick, 14);
        pick.setBackground(ui.shape(Ui.CARD, 22));
        pick.setPadding(ui.dp(4), ui.dp(4), ui.dp(4), ui.dp(4));
        String[] names = {"Monsters", "Pets", "Hall"};
        for (int i = 0; i < 3; i++) {
            int n = i;
            tabs[i] = ui.bold(ui.text(pick, names[i], 14, Ui.SOFT));
            tabs[i].setGravity(Gravity.CENTER);
            tabs[i].setLayoutParams(new LinearLayout.LayoutParams(0, ui.dp(44), 1));
            tabs[i].setOnClickListener(v -> pick(n));
        }
        grid = new GridView(c);
        grid.setNumColumns(4);
        grid.setVerticalSpacing(ui.dp(8));
        grid.setHorizontalSpacing(ui.dp(8));
        grid.setClipToPadding(false);
        grid.setVerticalScrollBarEnabled(false);
        grid.setSelector(new android.graphics.drawable.ColorDrawable(0));
        grid.setPadding(0, ui.dp(12), 0, ui.dp(20));
        grid.setAdapter(cells);
        view.addView(grid, new LinearLayout.LayoutParams(-1, 0, 1));
        pastScroll = new ScrollView(c);
        pastScroll.setVerticalScrollBarEnabled(false);
        past = ui.column(null);
        past.setPadding(0, 0, 0, ui.dp(20));
        pastScroll.addView(past);
        view.addView(pastScroll, new LinearLayout.LayoutParams(-1, 0, 1));
    }

    private void pick(int n) { tab = n; paint(); grid.setSelection(0); }

    void paint() {
        wild = PetStore.wild(c);
        forms = PetStore.forms(c);
        int m = found(wild), p = found(forms);
        count.setText((m + p) + "/144");
        bar.set((m + p) / 144f, Ui.SUN);
        List<String[]> gone = PetStore.past(c);
        note.setText(tab == MONSTERS ? m + " of 64 monsters beaten" : tab == PETS ? p + " of 80 pet forms raised" : gone.isEmpty() ? "Pets you have raised" : "Pets you have raised: " + gone.size());
        for (int i = 0; i < 3; i++) {
            tabs[i].setTextColor(i == tab ? Ui.INK : Ui.SOFT);
            tabs[i].setBackground(i == tab ? ui.shape(Ui.SUN, 18) : null);
            tabs[i].setSelected(i == tab);
        }
        grid.setVisibility(tab == PAST ? View.GONE : View.VISIBLE);
        pastScroll.setVisibility(tab == PAST ? View.VISIBLE : View.GONE);
        cells.notifyDataSetChanged();
        if (tab == PAST) paintPast(gone);
    }

    private static int found(String book) { int n = 0; for (char ch : book.toCharArray()) if (ch == '2') n++; return n; }

    private void paintPast(List<String[]> gone) {
        past.removeAllViews();
        if (gone.isEmpty()) {
            LinearLayout k = ui.card(past);
            k.setGravity(Gravity.CENTER_HORIZONTAL);
            ui.picture(k, "unk", 72);
            TextView t = ui.gap(ui.text(k, "Nobody here yet. Pets you have raised are remembered here.", 15, Ui.SOFT), 10);
            t.setGravity(Gravity.CENTER);
        }
        for (String[] f : gone) {                           // L|number|of|name|form|level|hours|wins|end
            int form = Integer.parseInt(f[4]), hours = Integer.parseInt(f[6]);
            LinearLayout k = ui.card(past);
            k.setOrientation(LinearLayout.HORIZONTAL);
            k.setGravity(Gravity.CENTER_VERTICAL);
            ui.picture(k, "p" + form, 76);
            LinearLayout w = ui.grow(ui.column(k));
            ((LinearLayout.LayoutParams) w.getLayoutParams()).leftMargin = ui.dp(14);
            ui.title(w, f[3], 21, Ui.TEXT);
            ui.text(w, Art.FORMS[form] + ", level " + f[5], 14, Ui.SUN);
            ui.text(w, "Lived " + age(hours) + ", " + f[7] + (f[7].equals("1") ? " win" : " wins"), 14, Ui.SOFT);
            ui.text(w, f[8].isEmpty() ? "Set free" : f[8].equals("-") ? "Died of neglect" : "Fell to " + f[8], 14, Ui.SOFT);
        }
    }

    static String age(long hours) { return hours < 24 ? hours + " h" : hours / 24 + " d"; }

    private final BaseAdapter cells = new BaseAdapter() {
        @Override public int getCount() { return tab == MONSTERS ? 64 : tab == PETS ? 80 : 0; }
        @Override public Object getItem(int i) { return i; }
        @Override public long getItemId(int i) { return i; }
        @Override public View getView(int i, View old, ViewGroup in) {
            LinearLayout k = (LinearLayout) old;
            if (k == null) {
                k = ui.column(null);
                k.setGravity(Gravity.CENTER_HORIZONTAL);
                k.setPadding(ui.dp(4), ui.dp(8), ui.dp(4), ui.dp(8));
                ui.picture(k, "unk", 60);
                TextView t = ui.text(k, "", 12, Ui.TEXT);
                t.setSingleLine();
            }
            int v = state(i);
            ImageView pic = (ImageView) k.getChildAt(0);
            TextView t = (TextView) k.getChildAt(1);
            ui.show(pic, sprite(i, true));
            if (v == 0) pic.setColorFilter(SHADOW, PorterDuff.Mode.SRC_IN); else pic.clearColorFilter();
            t.setText(v == 0 ? number(i) : name(i));
            t.setTextColor(v == 0 ? Ui.SOFT : Ui.TEXT);
            k.setBackground(ui.press(ui.shape(v == 2 ? Ui.CARD : 0xff161935, 16), 16));
            k.setContentDescription(v == 0 ? "Number " + number(i) + ", not found yet" : name(i));
            k.setOnClickListener(x -> open(i));
            return k;
        }
    };

    private int state(int i) { return (tab == MONSTERS ? wild : forms).charAt(i) - '0'; }
    private String name(int i) { return tab == MONSTERS ? Art.WILDS[i] : Art.FORMS[i]; }
    private int element(int i) { return tab == MONSTERS ? i % 8 : Art.ELEMENT[i]; }
    private String number(int i) { return String.format(Locale.ROOT, "%03d", tab == MONSTERS ? i + 1 : i + 65); }
    private String sprite(int i, boolean small) { return tab == MONSTERS ? (small ? "n" : "m") + i / 8 + i % 8 : "p" + i; }

    /** Which elements are strong against this one. */
    private static String weakTo(int element) {
        StringBuilder s = new StringBuilder();
        for (int e = 0; e < Art.BEATS.length; e++) for (int x : Art.BEATS[e]) if (x == element) s.append(s.length() > 0 ? ", " : "").append(Art.ELEMENTS[e]);
        return s.toString();
    }

    private void open(int i) {
        int v = state(i), e = element(i);
        Dialog d = new Dialog(c, R.style.Sheet);
        LinearLayout k = ui.column(null);
        k.setBackground(ui.shape(Ui.CARD, 28));
        k.setPadding(ui.dp(24), ui.dp(24), ui.dp(24), ui.dp(20));
        LinearLayout stage = ui.column(k);
        stage.setGravity(Gravity.CENTER);
        stage.setBackground(ui.shape(v == 0 ? Ui.GROUND : Art.COLORS[e] & 0xffffff | 0x38000000, 20));
        stage.setPadding(0, ui.dp(16), 0, ui.dp(16));
        ImageView pic = ui.picture(stage, sprite(i, false), 168);
        if (v == 0) pic.setColorFilter(SHADOW, PorterDuff.Mode.SRC_IN);
        ui.gap(ui.text(k, "No. " + number(i), 14, Ui.SOFT), 16);
        ui.title(k, v == 0 ? "???" : name(i), 30, Ui.TEXT);
        LinearLayout chips = ui.row(k);
        ui.gap(chips, 8);
        if (v > 0) ui.chip(chips, Art.ELEMENTS[e], Art.COLORS[e]);
        String[] words = tab == MONSTERS ? new String[]{"Not found yet", "Met", "Beaten"} : new String[]{"Not found yet", "Met", "Raised"};
        ui.chip(chips, words[v], v == 2 ? Ui.LEAF : Ui.SOFT);
        int form = i > 71 ? 9 : i % 9, sp = i > 71 ? i - 72 : i / 9;
        fact(k, tab == MONSTERS ? "When to find it" : "How to get it", tab == MONSTERS ? WHEN[e] : HOW[form]);
        if (tab == PETS) fact(k, "Species", Art.SPECIES[sp]);
        if (v > 0) fact(k, "Weak to", weakTo(e));
        ui.gap(ui.button(k, "Close", false, d::dismiss), 20);
        ScrollView s = new ScrollView(c);
        s.addView(k);
        d.setContentView(s);
        d.getWindow().setGravity(Gravity.BOTTOM);
        d.getWindow().setLayout(-1, -2);
        d.show();
    }

    private void fact(LinearLayout k, String what, String text) {
        ui.gap(ui.text(k, what, 13, Ui.SOFT), 14);
        ui.text(k, text, 16, Ui.TEXT);
    }
}
