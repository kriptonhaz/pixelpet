package id.pixelpet.nav;

import android.app.Notification;
import android.content.Context;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.RemoteViews;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** Looks at Google Maps notifications only; every other app is dropped on the first line. Songs come from the players themselves. */
public class MapsListener extends NotificationListenerService {
    private static final String MAPS = "com.google.android.apps.maps";
    private final Pace pace = new Pace();
    private String active;
    private Arrow arrow;
    /** Maps rewrites a new instruction several times at once: wait, then send only the last. */
    private static final long SETTLE_MS = 1200;
    private final android.os.Handler later = new android.os.Handler(android.os.Looper.getMainLooper());
    private Step waiting;
    private final Runnable flush = () -> { if (waiting != null) Sender.send(this, waiting); waiting = null; };

    @Override public void onListenerConnected() {
        arrow = new Arrow(this, MAPS);
        android.util.Log.i("PixelPetNav", arrow.selfCheck());
        if (songs == null) songs = new Songs(this); else songs.stop();
        songs.start();
        Sender.prefs(this).registerOnSharedPreferenceChangeListener(switches);
        Band.of(this).listen(false, true);
        for (StatusBarNotification n : getActiveNotifications()) onNotificationPosted(n);
    }

    @Override public void onNotificationPosted(StatusBarNotification n) {
        if (n == null || !MAPS.equals(n.getPackageName())) return;
        if (!n.isOngoing() || !Sender.prefs(this).getBoolean("on", true)) return;
        List<String> lines = lines(n.getNotification());
        Step s = Step.loose(lines);
        if (arrow == null || arrow.count() == 0) arrow = new Arrow(this, MAPS);
        String way = arrow.read(this, n.getNotification());
        if (!way.isEmpty()) s.turn = way;                    // the picture beats words such as street names
        if (s.metres < 0 && s.turn.isEmpty()) s = null;      // some other Maps notification
        // Kept for the app's own screen, to see what Maps wrote when something is misread.
        Sender.prefs(this).edit().putString("raw", String.join("\n", lines) + "\nArrow: " + arrow.note).putString("read", s == null ? "-" : s.title() + "\n" + s.detail()).apply();
        if (s == null) return;
        active = n.getKey();
        direct(s);
        if (!Sender.prefs(this).getBoolean("notif", false)) return;
        boolean worth = pace.worth(s);
        if (waiting != null) { waiting = s; return; }        // the timer sends the newest text
        if (!worth) return;
        waiting = s;
        if (pace.fresh) later.postDelayed(flush, SETTLE_MS); else flush.run();
    }

    private Step shown;
    private boolean settling;
    private String key = "";
    private final Runnable tell = this::tell;

    /** Every change goes to the PixelPet screen; a new instruction waits until Maps has settled on it. */
    private void direct(Step s) {
        shown = s;
        if (settling) return;
        if (s.key().equals(key)) { tell(); return; }
        settling = true;
        later.postDelayed(tell, SETTLE_MS);
    }

    private void tell() {
        settling = false;
        if (shown == null) return;
        key = shown.key();
        Band.of(this).show(Wire.line(shown));
    }

    private Songs songs;
    private final android.content.SharedPreferences.OnSharedPreferenceChangeListener switches = (p, k) -> {
        if (songs != null && ("on".equals(k) || "songs".equals(k))) songs.soon();
    };

    @Override public void onListenerDisconnected() {
        Band.of(this).listen(false, false);
        quiet();
        Sender.prefs(this).unregisterOnSharedPreferenceChangeListener(switches);
        if (songs != null) songs.stop();
    }

    private void quiet() {
        later.removeCallbacks(tell);
        settling = false;
        shown = null;
        key = "";
        Band.of(this).stop();
    }

    @Override public void onNotificationRemoved(StatusBarNotification n) {
        if (n == null || !MAPS.equals(n.getPackageName()) || !n.getKey().equals(active)) return;
        active = null;
        waiting = null;
        later.removeCallbacks(flush);
        quiet();
        pace.reset();
        Sender.clear(this);
    }

    private List<String> lines(Notification n) {
        Set<String> out = new LinkedHashSet<>();
        Bundle x = n.extras;
        for (String k : new String[]{Notification.EXTRA_TITLE, Notification.EXTRA_TITLE_BIG, Notification.EXTRA_TEXT, Notification.EXTRA_BIG_TEXT}) add(out, x.getCharSequence(k));
        CharSequence[] more = x.getCharSequenceArray(Notification.EXTRA_TEXT_LINES);
        if (more != null) for (CharSequence c : more) add(out, c);
        if (Step.read(new ArrayList<>(out)) == null) {       // older layouts keep the text in a custom view
            for (RemoteViews v : new RemoteViews[]{n.bigContentView, n.contentView}) {
                if (v == null) continue;
                try {
                    Context maps = createPackageContext(MAPS, 0);
                    walk(v.apply(maps, new FrameLayout(maps)), out);
                } catch (Exception | LinkageError e) { /* the plain fields above are all we have */ }
            }
        }
        return new ArrayList<>(out);
    }

    private static void walk(View v, Set<String> out) {
        if (v instanceof TextView) add(out, ((TextView) v).getText());
        if (v instanceof ViewGroup) for (int i = 0; i < ((ViewGroup) v).getChildCount(); i++) walk(((ViewGroup) v).getChildAt(i), out);
    }

    private static void add(Set<String> out, CharSequence c) {
        String s = c == null ? "" : c.toString().trim();
        if (!s.isEmpty() && !s.equalsIgnoreCase("Google Maps") && !s.equalsIgnoreCase("Maps")) out.add(s);
    }
}
