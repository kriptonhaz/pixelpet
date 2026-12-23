package id.pixelpet.nav;

import android.content.Context;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

/** The weather Samsung's own app shows on this phone. Read from that app, never from the internet. */
final class Sky {
    private static final String APP = "com.sec.android.daemonapp", FROM = "content://com.samsung.android.weather.content.provider.level.dangerous/";
    static final String PERMISSION = "com.samsung.android.weather.permission.READ_DANGEROUS_PROVIDER";
    private static final long KEEP_MS = 60000, OLD_MS = 3 * 3600000L;
    private static final ExecutorService work = Executors.newSingleThreadExecutor();

    int kind, now, high;
    long at;
    String town = "", sunset = "", days = "", error = "";

    private static Sky last;
    private static long read;

    static boolean available(Context c) {
        try { c.getPackageManager().getPackageInfo(APP, 0); return true; } catch (PackageManager.NameNotFoundException e) { return false; }
    }

    static boolean allowed(Context c) { return c.checkSelfPermission(PERMISSION) == PackageManager.PERMISSION_GRANTED; }

    static boolean chosen(Context c) { return Sender.prefs(c).getBoolean("samsungSky", true) && available(c); }

    boolean fresh() { return kind > 0 && System.currentTimeMillis() - at < OLD_MS; }

    /** What to tell the band; the answer comes on the main thread. */
    static void line(Context c, Consumer<String> then) {
        if (!chosen(c)) { then.accept("W|0"); return; }
        get(c, false, s -> then.accept(s.fresh() ? Sort.line(s.kind, s.now, s.high, (System.currentTimeMillis() - s.at) / 60000, s.town, s.sunset, s.days) : "W|0"));
    }

    static void get(Context c, boolean anew, Consumer<Sky> then) {
        Context app = c.getApplicationContext();
        work.execute(() -> {
            if (anew || last == null || System.currentTimeMillis() - read > KEEP_MS) { last = load(app); read = System.currentTimeMillis(); }
            Sky s = last;
            new Handler(Looper.getMainLooper()).post(() -> then.accept(s));
        });
    }

    private static Sky load(Context c) {
        Sky s = new Sky();
        if (!allowed(c)) { s.error = "Let PixelPet Link read Samsung's weather."; return s; }
        try {
            String key;
            try (Cursor q = c.getContentResolver().query(Uri.parse(FROM + "weatherinfo"), null, null, null, null)) {
                if (q == null || !q.moveToFirst()) { s.error = "The weather app has no data yet."; return s; }
                do { key = text(q, "COL_WEATHER_KEY"); } while (!key.endsWith("current") && q.moveToNext());   // where the phone is, if known
                if (q.isAfterLast()) { q.moveToFirst(); key = text(q, "COL_WEATHER_KEY"); }
                s.kind = Sort.kind(text(q, "COL_WEATHER_PROVIDER_NAME"), number(q, "COL_WEATHER_ICON_NUM"), text(q, "COL_WEATHER_WEATHER_TEXT"));
                s.now = number(q, "COL_WEATHER_CURRENT_TEMP");
                s.high = number(q, "COL_WEATHER_HIGH_TEMP");
                s.town = text(q, "COL_WEATHER_NAME");
                s.at = Math.min(System.currentTimeMillis(), q.getLong(q.getColumnIndexOrThrow("COL_WEATHER_UPDATE_TIME")));
                long sun = q.getLong(q.getColumnIndexOrThrow("COL_WEATHER_SUNSET_TIME"));
                if (sun > 0) s.sunset = new SimpleDateFormat("H:mm", Locale.ROOT).format(new Date(sun));
            }
            String provider = "TWC";
            Calendar day = Calendar.getInstance();
            int today = day.get(Calendar.YEAR) * 1000 + day.get(Calendar.DAY_OF_YEAR), count = 0;
            StringBuilder days = new StringBuilder();
            try (Cursor q = c.getContentResolver().query(Uri.parse(FROM + "weatherinfo_daily"), null, null, null, "COL_DAILY_TIME")) {
                while (q != null && q.moveToNext() && count < 6) {
                    if (!key.equals(text(q, "COL_WEATHER_KEY"))) continue;
                    day.setTimeInMillis(q.getLong(q.getColumnIndexOrThrow("COL_DAILY_TIME")));
                    if (day.get(Calendar.YEAR) * 1000 + day.get(Calendar.DAY_OF_YEAR) < today) continue;
                    int kind = Sort.kind(provider, number(q, "COL_DAILY_ICON_NUM"), text(q, "COL_DAILY_WEATHER_TEXT"));
                    if (kind == Sort.NONE) break;           // a gap would shift the days after it
                    days.append(count++ > 0 ? ";" : "").append(kind).append(',').append(number(q, "COL_DAILY_HIGH_TEMP")).append(',').append(number(q, "COL_DAILY_LOW_TEMP"));
                }
            }
            s.days = days.toString();
        } catch (RuntimeException e) {                       // no access, or another version of Samsung's app
            Log.w("PixelPetNav", "Samsung weather: " + e);
            s.kind = Sort.NONE;
            s.error = "Samsung's weather cannot be read on this phone.";
        }
        return s;
    }

    private static String text(Cursor q, String col) { String t = q.getString(q.getColumnIndexOrThrow(col)); return t == null ? "" : t; }
    private static int number(Cursor q, String col) { return (int) Math.round(q.getDouble(q.getColumnIndexOrThrow(col))); }
}
