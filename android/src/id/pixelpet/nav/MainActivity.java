package id.pixelpet.nav;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.ComponentName;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.text.SimpleDateFormat;
import java.util.Arrays;
import java.util.Date;
import java.util.Locale;

/** Four screens: the pet, its album, directions and settings. The pet lives on the band; nothing here can change it. */
public class MainActivity extends Activity implements SharedPreferences.OnSharedPreferenceChangeListener {
    private static final String[][] SAMPLES = {{"200 m", "Belok kiri ke Jl. Contoh"}, {"80 m", "Belok kanan ke Jl. Mawar"}, {"1,2 km", "Lurus di Jl. Melati"}};
    private static final String[] TABS = {"Pet", "Pixiary", "Navigate", "Settings"}, ICONS = {"heart", "b_book", "b_compass", "b_more"};
    private static final String[] SKY = {"No data yet", "Sunny", "Hot", "Cloudy", "Rain", "Storm", "Snow", "Fog"};
    private final Handler h = new Handler(Looper.getMainLooper());
    private final Runnable clock = this::beat, endSample = () -> Band.of(this).stop();
    private Ui ui;
    private Dex dex;
    private View[] pages;
    private LinearLayout[] tabs;
    private int tab, sample;
    // pet
    private PetScene scene;
    private TextView name, live, form, level, xpText, hpText, skyTitle, skyText, help, notice;
    private Ui.Bar xp, hp;
    private LinearLayout chips, facts, meters;
    private ImageView skyPic;
    // directions
    private ImageView arrow;
    private TextView far, turn, road;
    // settings
    private TextView allowSky, access, link, weather, fromSamsung, fromFitness, raw;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        Art.load(this);
        ui = new Ui(this);
        dex = new Dex(ui);
        if (Build.VERSION.SDK_INT >= 29) getWindow().setNavigationBarContrastEnforced(false);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        LinearLayout all = ui.column(null);
        FrameLayout middle = new FrameLayout(this);
        all.addView(middle, new LinearLayout.LayoutParams(-1, 0, 1));
        View pet = petPage(), way = wayPage(), set = setPage();
        pages = new View[]{pet, dex.view, way, set};
        for (View v : pages) middle.addView(v, new FrameLayout.LayoutParams(-1, -1));
        LinearLayout bar = ui.row(all);
        bar.setBackgroundColor(Ui.CARD);
        tabs = new LinearLayout[4];
        for (int i = 0; i < 4; i++) {
            int n = i;
            LinearLayout t = tabs[i] = ui.column(null);
            t.setGravity(Gravity.CENTER);
            t.setPadding(0, ui.dp(8), 0, ui.dp(8));
            ui.picture(t, ICONS[i], 28);
            ui.bold(ui.gap(ui.text(t, TABS[i], 12, Ui.SOFT), 3));
            t.setContentDescription(TABS[i]);
            t.setOnClickListener(v -> go(n));
            bar.addView(t, new LinearLayout.LayoutParams(0, -2, 1));
        }
        all.setOnApplyWindowInsetsListener((v, in) -> {
            int top = in.getSystemWindowInsetTop();
            for (int i = 1; i < 4; i++) pages[i].setPadding(pages[i].getPaddingLeft(), top, pages[i].getPaddingRight(), 0);
            bar.setPadding(0, 0, 0, in.getSystemWindowInsetBottom());
            return in;
        });
        setContentView(all);
        go(b == null ? 0 : b.getInt("tab"));
    }

    @Override protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); b.putInt("tab", tab); }

    private void go(int n) {
        tab = n;
        for (int i = 0; i < 4; i++) {
            pages[i].setVisibility(i == n ? View.VISIBLE : View.GONE);
            tabs[i].setAlpha(i == n ? 1 : 0.6f);
            tabs[i].setSelected(i == n);
            ((TextView) tabs[i].getChildAt(1)).setTextColor(i == n ? Ui.SUN : Ui.SOFT);
        }
        refresh();
    }

    private ScrollView scroll(LinearLayout col) {
        ScrollView s = new ScrollView(this);
        s.setVerticalScrollBarEnabled(false);
        s.setFillViewport(true);
        s.addView(col);
        return s;
    }

    // --- the pet ---
    private View petPage() {
        LinearLayout col = ui.column(null);
        scene = new PetScene(this);
        col.addView(scene, new LinearLayout.LayoutParams(-1, -2));
        LinearLayout sheet = ui.column(col);
        ui.gap(sheet, -22);
        android.graphics.drawable.GradientDrawable round = ui.shape(Ui.GROUND, 0);
        float r = ui.dp(26);
        round.setCornerRadii(new float[]{r, r, r, r, 0, 0, 0, 0});
        sheet.setBackground(round);
        sheet.setPadding(ui.dp(20), ui.dp(20), ui.dp(20), ui.dp(24));

        LinearLayout head = ui.row(sheet);
        name = ui.grow(ui.title(head, "", 32, Ui.TEXT));
        live = ui.chip(head, "", Ui.LEAF);
        LinearLayout under = ui.row(sheet);
        form = ui.grow(ui.text(under, "", 16, Ui.SUN));
        level = ui.number(under, "", 19, Ui.TEXT);

        help = ui.gap(ui.text(sheet, "", 15, Ui.SOFT), 10);
        notice = ui.gap(ui.text(sheet, "A permission is missing. Tap to open Settings.", 14, Ui.INK), 14);
        notice.setBackground(ui.press(ui.shape(Ui.SUN, 16), 16));
        notice.setPadding(ui.dp(16), ui.dp(14), ui.dp(16), ui.dp(14));
        notice.getLayoutParams().width = -1;
        notice.setOnClickListener(v -> go(3));

        meters = ui.card(sheet);
        hpText = meter(meters, "HP");
        hp = ui.gap(ui.bar(meters), 6);
        xpText = meter(meters, "XP");
        ui.gap((View) xpText.getParent(), 14);
        xp = ui.gap(ui.bar(meters), 6);
        chips = ui.row(meters);
        ui.gap(chips, 16);

        facts = ui.card(sheet);
        facts.setOrientation(LinearLayout.HORIZONTAL);

        LinearLayout sky = ui.card(sheet);
        sky.setOrientation(LinearLayout.HORIZONTAL);
        sky.setGravity(Gravity.CENTER_VERTICAL);
        skyPic = ui.picture(sky, "b_w0", 52);
        LinearLayout words = ui.grow(ui.column(sky));
        ((LinearLayout.LayoutParams) words.getLayoutParams()).leftMargin = ui.dp(14);
        skyTitle = ui.bold(ui.text(words, "", 17, Ui.TEXT));
        skyText = ui.text(words, "", 14, Ui.SOFT);
        return scroll(col);
    }

    private TextView meter(LinearLayout in, String what) {
        LinearLayout r = ui.row(in);
        ui.grow(ui.text(r, what, 14, Ui.SOFT));
        return ui.bold(ui.text(r, "", 14, Ui.TEXT));
    }

    private void fact(String value, String what) {
        LinearLayout k = ui.grow(ui.column(facts));
        k.setGravity(Gravity.CENTER);
        ui.number(k, value, 20, Ui.TEXT);
        ui.text(k, what, 13, Ui.SOFT);
    }

    private void paintPet() {
        PetState s = PetStore.pet(this);
        boolean on = PetStore.live(this, s), egg = s != null && s.stage == 0;
        scene.set(s, on);
        boolean ready = granted() && Band.allowed(this) && (!Sky.chosen(this) || Sky.allowed(this));
        notice.setVisibility(ready ? View.GONE : View.VISIBLE);
        for (View v : new View[]{live, level, form}) v.setVisibility(s == null ? View.GONE : View.VISIBLE);
        for (View v : new View[]{meters, facts}) v.setVisibility(s == null || egg ? View.GONE : View.VISIBLE);
        if (s == null) {
            name.setText("No pet yet");
            help.setText("Open PixelPet on your band and keep the screen on for a few seconds. Your pet will show up here.\n\nNeeds PixelPet 2.7 on the band, and Mi Fitness connected.");
            return;
        }
        name.setText(egg ? "Egg" : s.name);
        live.setText(on ? "Live" : ago(PetStore.at(this)));
        live.setTextColor(on ? Ui.LEAF : Ui.SOFT);
        live.setBackground(ui.shape(on ? 0x2a7be08a : 0x2aadb2d8, 20));
        form.setText(egg ? "Not hatched yet" : Art.FORMS[s.formId()] + (s.died > 0 ? ", gone" : ""));
        level.setText(egg ? "" : "Lv " + s.lv);
        help.setText(on ? "Care and battles happen on the band." : "Last seen on the band. Open PixelPet there to update.");
        if (egg) return;
        hpText.setText(s.hp + "%");
        hp.set(s.hp / 100f, s.hp > 50 ? Ui.LEAF : s.hp > 25 ? Ui.SUN : Ui.CORAL);
        xpText.setText(s.need == 0 ? "Top level" : s.xp + " / " + s.need);
        xp.set(s.need == 0 ? 1 : (float) s.xp / s.need, 0xff7fb0ff);
        chips.removeAllViews();
        int e = Art.ELEMENT[s.formId()];
        ui.chip(chips, Art.ELEMENTS[e], Art.COLORS[e]);
        ui.chip(chips, s.night ? "Night pet" : "Day pet", s.night ? 0xffb9a6ff : Ui.SUN);
        facts.removeAllViews();
        long hours = Math.max(0, ((s.died > 0 ? s.died : System.currentTimeMillis()) - s.born) / 3600000);
        fact(Dex.age(hours), "age");
        fact(String.valueOf(s.wins), "wins");
        fact(String.format(Locale.US, "%,d", s.steps), "steps today");
    }

    private void paintSky() {
        PetState s = PetStore.pet(this);
        if (!Sky.chosen(this)) {
            int wx = s == null ? 0 : s.wx;
            ui.show(skyPic, "b_w" + wx);
            skyTitle.setText(SKY[wx]);
            skyText.setText("From Mi Fitness, same as the band");
            return;
        }
        Sky.get(this, false, k -> {
            if (isDestroyed()) return;
            int wx = !k.fresh() ? 0 : (k.kind == 1 || k.kind == 3) && k.high >= 33 && k.high < 60 ? 2 : k.kind;
            ui.show(skyPic, "b_w" + wx);
            skyTitle.setText(wx == 0 ? "No data yet" : SKY[wx] + ", " + k.now + "°");
            skyText.setText(!k.error.isEmpty() ? k.error : !k.fresh() ? "Open Samsung Weather to update it." : k.town + ", Samsung Weather at " + new SimpleDateFormat("H:mm", Locale.ROOT).format(new Date(k.at)));
            weather.setText(k.fresh() ? "Now: " + SKY[wx].toLowerCase() + ", " + k.now + "° in " + k.town : skyText.getText());
        });
    }

    private static String ago(long at) {
        long m = Math.max(0, System.currentTimeMillis() - at) / 60000;
        return m < 1 ? "Just now" : m < 60 ? m + " min ago" : m < 1440 ? m / 60 + " h ago" : m / 1440 + " d ago";
    }

    // --- directions ---
    private LinearLayout page(String title, String about) {
        LinearLayout col = ui.column(null);
        col.setPadding(ui.dp(20), 0, ui.dp(20), ui.dp(24));
        ui.gap(ui.title(col, title, 32, Ui.TEXT), 12);
        ui.text(col, about, 15, Ui.SOFT);
        return col;
    }

    private View wayPage() {
        LinearLayout col = page("Navigate", "Turns from Google Maps, on the PixelPet screen.");
        LinearLayout k = ui.card(col);
        k.setGravity(Gravity.CENTER_HORIZONTAL);
        k.setPadding(ui.dp(18), ui.dp(26), ui.dp(18), ui.dp(26));
        far = ui.number(k, "", 44, Ui.TEXT);
        arrow = ui.gap(ui.picture(k, "a_wait", 128), 8);
        turn = ui.gap(ui.bold(ui.text(k, "", 22, Ui.SUN)), 10);
        road = ui.text(k, "", 16, Ui.SOFT);
        road.setGravity(Gravity.CENTER);
        ui.gap(ui.button(col, "Send a sample to the band", true, () -> {
            Step s = Step.read(Arrays.asList(SAMPLES[sample++ % SAMPLES.length]));
            Band.of(this).show(Wire.line(s));
            if (Sender.prefs(this).getBoolean("notif", false)) Sender.send(this, s);
            h.removeCallbacks(endSample);
            h.postDelayed(endSample, 20000);
        }), 14);
        LinearLayout t = ui.card(col);
        SharedPreferences p = Sender.prefs(this);
        ui.toggle(t, "Send directions to the band", "Opens by itself while PixelPet is on", p.getBoolean("on", true), (v, yes) -> {
            p.edit().putBoolean("on", yes).apply();
            if (!yes) { Sender.clear(this); Band.of(this).stop(); }
        });
        ui.toggle(t, "Also send as notifications", "For when PixelPet is closed", p.getBoolean("notif", false), (v, yes) -> {
            p.edit().putBoolean("notif", yes).apply();
            if (!yes) Sender.clear(this);
            else if (Build.VERSION.SDK_INT >= 33) requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
        });
        return scroll(col);
    }

    private void paintWay() {
        String[] f = Band.of(this).showing().split("\\|", -1);     // N|arrow|metres|turn|road
        boolean on = f.length >= 5;
        int m = on ? Integer.parseInt(f[2]) : 0;
        far.setVisibility(m > 0 ? View.VISIBLE : View.GONE);
        far.setText(m >= 1000 ? String.format(Locale.US, "%.1f km", m / 1000f) : m + " m");
        ui.show(arrow, "a_" + (on ? f[1] : "wait"));
        turn.setText(on ? Wire.english(f[3]) : "No directions yet");
        road.setText(on ? f[4] : "Start navigation in Google Maps, then open PixelPet on your band.");
    }

    // --- settings ---
    private View setPage() {
        LinearLayout col = page("Settings", "PixelPet Link connects your phone and your band.");
        LinearLayout k = ui.card(col);
        ui.bold(ui.text(k, "Connection", 17, Ui.TEXT));
        access = check(k, "Notification access", v -> startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)));
        link = check(k, "Bluetooth to the band", v -> {
            if (Band.allowed(this)) { Band.of(this).listen(true, true); return; }
            if (!Sender.prefs(this).getBoolean("askedBt", false)) {
                Sender.prefs(this).edit().putBoolean("askedBt", true).apply();
                requestPermissions(new String[]{Manifest.permission.BLUETOOTH_CONNECT}, 1);
            } else details();
        });

        LinearLayout w = ui.card(col);
        ui.bold(ui.text(w, "Weather source", 17, Ui.TEXT));
        LinearLayout pick = ui.row(w);
        ui.gap(pick, 12);
        pick.setBackground(ui.shape(Ui.GROUND, 22));
        pick.setPadding(ui.dp(4), ui.dp(4), ui.dp(4), ui.dp(4));
        fromSamsung = choice(pick, "Samsung", true);
        fromFitness = choice(pick, "Mi Fitness", false);
        weather = ui.gap(ui.text(w, "", 14, Ui.TEXT), 12);
        allowSky = ui.gap(ui.button(w, "Allow Samsung weather", true, this::askSky), 12);
        ui.gap(ui.text(w, "For the sky and the forecast in PixelPet. The watch face keeps using Mi Fitness.", 13, Ui.SOFT), 6);

        LinearLayout m = ui.card(col);
        ui.toggle(m, "Show the song that is playing", "The title appears on the band and the pet dances", Sender.prefs(this).getBoolean("songs", true), (v, yes) -> Sender.prefs(this).edit().putBoolean("songs", yes).apply());

        LinearLayout a = ui.card(col);
        ui.bold(ui.text(a, "Data and privacy", 17, Ui.TEXT));
        ui.gap(ui.text(a, "This app has no internet permission. It reads only Maps notifications, song titles and the weather on this phone. The pet comes from the band and cannot be changed here.", 14, Ui.SOFT), 6);

        raw = ui.gap(ui.text(col, "", 13, Ui.SOFT), 16);
        raw.setPadding(ui.dp(4), ui.dp(8), ui.dp(4), ui.dp(8));
        raw.setOnClickListener(v -> { more = !more; paintSet(); });
        ui.gap(ui.text(col, "PixelPet Link " + version() + ", made by kriptonhaz", 13, Ui.SOFT), 6);
        return scroll(col);
    }
    private boolean more;

    private void askSky() {
        SharedPreferences p = Sender.prefs(this);
        if (!p.getBoolean("askedSky", false) || shouldShowRequestPermissionRationale(Sky.PERMISSION)) {
            p.edit().putBoolean("askedSky", true).apply();
            requestPermissions(new String[]{Sky.PERMISSION}, 2);
        } else details();
    }

    /** Android asks only twice; after that the user finds the permission here. */
    private void details() { startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + getPackageName()))); }

    private String version() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (PackageManager.NameNotFoundException e) { return ""; } }

    private TextView check(LinearLayout in, String title, View.OnClickListener go) {
        LinearLayout r = ui.column(in);
        r.setPadding(0, ui.dp(12), 0, 0);
        ui.text(r, title, 16, Ui.TEXT);
        TextView t = ui.text(r, "", 14, Ui.SOFT);
        r.setOnClickListener(go);
        return t;
    }

    private TextView choice(LinearLayout in, String s, boolean samsung) {
        TextView t = ui.bold(ui.text(in, s, 14, Ui.SOFT));
        t.setGravity(Gravity.CENTER);
        t.setLayoutParams(new LinearLayout.LayoutParams(0, ui.dp(44), 1));
        t.setOnClickListener(v -> {
            if (samsung && !Sky.available(this)) return;
            Sender.prefs(this).edit().putBoolean("samsungSky", samsung).apply();
            Band.of(this).tellSky();
            refresh();
        });
        return t;
    }

    private boolean granted() { return getSystemService(NotificationManager.class).isNotificationListenerAccessGranted(new ComponentName(this, MapsListener.class)); }

    private void paintSet() {
        boolean a = granted(), b = Band.allowed(this), s = Sky.chosen(this), linked = Band.of(this).linked();
        access.setText(a ? "On" : "Off. Tap, then turn on PixelPet Link.");
        access.setTextColor(a ? Ui.LEAF : Ui.SUN);
        link.setText(!b ? "Not allowed yet. Tap, then allow nearby devices." : linked ? "Connected through Mi Fitness" : Sender.prefs(this).getString("band", "Not connected"));
        link.setTextColor(linked ? Ui.LEAF : Ui.SUN);
        for (TextView t : new TextView[]{fromSamsung, fromFitness}) {
            boolean on = (t == fromSamsung) == s;
            t.setTextColor(on ? Ui.INK : Ui.SOFT);
            t.setBackground(on ? ui.shape(Ui.SUN, 18) : null);
            t.setSelected(on);
        }
        allowSky.setVisibility(s && !Sky.allowed(this) ? View.VISIBLE : View.GONE);
        if (!s) weather.setText(Sky.available(this) ? "Same as the band's own weather" : "This phone does not have Samsung's weather app.");
        SharedPreferences p = Sender.prefs(this);
        raw.setText(!more ? "Tap to see the last text from Maps" : p.contains("raw") ? Wire.english(p.getString("read", "")) + "\n\nOriginal text:\n" + p.getString("raw", "") : "No text from Maps yet");
    }

    // --- keeping up ---
    @Override protected void onResume() {
        super.onResume();
        Sender.prefs(this).registerOnSharedPreferenceChangeListener(this);
        PetStore.prefs(this).registerOnSharedPreferenceChangeListener(this);
        Band.of(this).listen(true, true);
        beat();
    }

    @Override protected void onPause() {
        h.removeCallbacks(clock);
        Sender.prefs(this).unregisterOnSharedPreferenceChangeListener(this);
        PetStore.prefs(this).unregisterOnSharedPreferenceChangeListener(this);
        Band.of(this).listen(true, false);
        super.onPause();
    }

    /** The band may fall silent, and that has to show too. */
    private void beat() {
        h.removeCallbacks(clock);
        refresh();
        h.postDelayed(clock, 5000);
    }

    @Override public void onRequestPermissionsResult(int code, String[] names, int[] results) {
        Band.of(this).listen(true, true);
        Sky.get(this, true, s -> { Band.of(this).tellSky(); if (!isDestroyed()) refresh(); });
    }
    @Override public void onSharedPreferenceChanged(SharedPreferences p, String key) { runOnUiThread(this::refresh); }

    private String dexKey = "";
    private void refresh() {
        if (tab == 0) paintPet();
        if (tab == 0 || tab == 3) paintSky();
        if (tab == 1) {
            String key = PetStore.wild(this) + PetStore.forms(this) + PetStore.prefs(this).getInt("past", 0);
            if (!key.equals(dexKey)) { dexKey = key; dex.paint(); }
        }
        if (tab == 2) paintWay();
        if (tab == 3) paintSet();
    }
}
