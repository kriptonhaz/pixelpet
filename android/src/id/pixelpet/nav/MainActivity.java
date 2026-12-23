package id.pixelpet.nav;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.ComponentName;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.text.Editable;
import android.text.InputFilter;
import android.text.TextWatcher;
import android.view.View;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import java.util.Arrays;

public class MainActivity extends Activity implements SharedPreferences.OnSharedPreferenceChangeListener {
    private static final int GREEN = 0xff4cbb5c, AMBER = 0xffffd640, GREY = 0xffa8a8c0;
    private static final String[][] SAMPLES = {{"200 m", "Belok kiri ke Jl. Contoh"}, {"80 m", "Belok kanan ke Jl. Mawar"}, {"1,2 km", "Lurus di Jl. Melati"}};
    private TextView access, link, seen;
    private int sample;
    private final Runnable endSample = () -> Band.of(this).stop();

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        int p = dp(20);
        col.setPadding(p, p, p, p);
        col.setOnApplyWindowInsetsListener((v, in) -> {
            v.setPadding(p, p + in.getSystemWindowInsetTop(), p, p + in.getSystemWindowInsetBottom());
            return in;
        });
        text(col, "PixelPet Nav", 28, Color.WHITE).setTypeface(Typeface.DEFAULT_BOLD);
        text(col, "Petunjuk arah Google Maps dan lagu yang diputar, langsung di layar PixelPet.", 15, GREY);

        access = card(col, v -> startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)));
        link = card(col, v -> {
            if (Band.allowed(this)) return;
            if (!Sender.prefs(this).getBoolean("askedBt", false)) {
                Sender.prefs(this).edit().putBoolean("askedBt", true).apply();
                requestPermissions(new String[]{Manifest.permission.BLUETOOTH_CONNECT}, 1);
            } else startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + getPackageName())));
        });
        paint(card(col, null), "3. Buka di jam", "PixelPet > More > Navigate, lalu mulai navigasi di Maps.", GREY);

        text(col, "Nama hewanmu", 15, GREY);
        EditText name = new EditText(this);
        name.setSingleLine();
        name.setTextColor(Color.WHITE);
        name.setHintTextColor(GREY);
        name.setHint("mis. Basil");
        name.setFilters(new InputFilter[]{new InputFilter.LengthFilter(12)});
        name.setText(Sender.prefs(this).getString("name", ""));
        name.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int c, int d) {}
            public void onTextChanged(CharSequence s, int a, int c, int d) {}
            public void afterTextChanged(Editable e) { Sender.prefs(MainActivity.this).edit().putString("name", e.toString()).apply(); }
        });
        col.addView(name);

        Switch on = new Switch(this);
        on.setText("Kirim ke jam");
        on.setTextColor(Color.WHITE);
        on.setTextSize(17);
        on.setPadding(0, dp(12), 0, dp(12));
        on.setChecked(Sender.prefs(this).getBoolean("on", true));
        on.setOnCheckedChangeListener((v, yes) -> { Sender.prefs(this).edit().putBoolean("on", yes).apply(); if (!yes) { Sender.clear(this); Band.of(this).stop(); } });
        col.addView(on);

        Switch songs = new Switch(this);
        songs.setText("Tampilkan lagu yang diputar");
        songs.setTextColor(Color.WHITE);
        songs.setTextSize(17);
        songs.setPadding(0, dp(12), 0, dp(12));
        songs.setChecked(Sender.prefs(this).getBoolean("songs", true));
        songs.setOnCheckedChangeListener((v, yes) -> Sender.prefs(this).edit().putBoolean("songs", yes).apply());
        col.addView(songs);

        Switch also = new Switch(this);
        also.setText("Kirim arah juga sebagai notifikasi");
        also.setTextColor(Color.WHITE);
        also.setTextSize(17);
        also.setPadding(0, dp(12), 0, dp(12));
        also.setChecked(Sender.prefs(this).getBoolean("notif", false));
        also.setOnCheckedChangeListener((v, yes) -> {
            Sender.prefs(this).edit().putBoolean("notif", yes).apply();
            if (!yes) Sender.clear(this);
            else if (Build.VERSION.SDK_INT >= 33) requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
        });
        col.addView(also);

        Button test = new Button(this);
        test.setText("Kirim contoh arah ke jam");
        test.setAllCaps(false);
        test.setOnClickListener(v -> {
            Step s = Step.read(Arrays.asList(SAMPLES[sample++ % SAMPLES.length]));
            Band.of(this).show(Wire.line(s));
            if (Sender.prefs(this).getBoolean("notif", false)) Sender.send(this, s);
            v.removeCallbacks(endSample);
            v.postDelayed(endSample, 20000);
        });
        col.addView(test);

        text(col, "Terakhir dibaca dari Maps", 15, GREY);
        seen = text(col, "", 15, Color.WHITE);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(col);
        setContentView(scroll);
    }

    @Override protected void onResume() {
        super.onResume();
        Sender.prefs(this).registerOnSharedPreferenceChangeListener(this);
        refresh();
    }

    @Override protected void onPause() {
        Sender.prefs(this).unregisterOnSharedPreferenceChangeListener(this);
        super.onPause();
    }

    @Override public void onRequestPermissionsResult(int code, String[] names, int[] results) { refresh(); }
    @Override public void onSharedPreferenceChanged(SharedPreferences p, String key) { runOnUiThread(this::refresh); }

    private void refresh() {
        NotificationManager nm = getSystemService(NotificationManager.class);
        boolean a = nm.isNotificationListenerAccessGranted(new ComponentName(this, MapsListener.class)), n = Band.allowed(this);
        paint(access, "1. Akses notifikasi" + (a ? "  ✓" : ""), a ? "Sudah aktif. Hanya notifikasi Maps dan info lagu yang diproses." : "Ketuk, lalu nyalakan PixelPet Nav.", a ? GREEN : AMBER);
        paint(link, "2. Izin Bluetooth" + (n ? "  ✓" : ""), n ? Sender.prefs(this).getString("band", "Sudah aktif.") : "Ketuk, lalu izinkan perangkat di sekitar.", n ? GREEN : AMBER);
        SharedPreferences p = Sender.prefs(this);
        seen.setText(p.contains("raw") ? p.getString("read", "") + "\n\nTeks asli:\n" + p.getString("raw", "") : "Belum ada. Mulai navigasi di Maps.");
    }

    private TextView text(LinearLayout col, String s, int size, int color) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setPadding(0, dp(8), 0, dp(4));
        col.addView(t);
        return t;
    }

    private TextView card(LinearLayout col, View.OnClickListener tap) {
        TextView t = new TextView(this);
        t.setTextSize(15);
        t.setPadding(dp(16), dp(14), dp(16), dp(14));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = dp(10);
        t.setOnClickListener(tap);
        col.addView(t, lp);
        return t;
    }

    private void paint(TextView t, String title, String body, int color) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(0xff1c1c2a);
        g.setCornerRadius(dp(14));
        g.setStroke(dp(1), color);
        t.setBackground(g);
        t.setTextColor(Color.WHITE);
        t.setText(title + "\n" + body);
    }

    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
}
