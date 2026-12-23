package id.pixelpet.nav;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.drawable.Icon;

/** Posts an ordinary, silent notification. Mi Fitness copies it to the band, which buzzes. */
final class Sender {
    private static final String CHANNEL = "arah";
    private static int last = 100;

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("nav", Context.MODE_PRIVATE); }

    static void send(Context c, Step s) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        NotificationChannel ch = new NotificationChannel(CHANNEL, "Directions", NotificationManager.IMPORTANCE_DEFAULT);
        ch.setSound(null, null);
        nm.createNotificationChannel(ch);
        String pet = prefs(c).getString("name", "").trim();
        clear(c);
        last = last == 100 ? 101 : 100;                    // a new id, so it counts as a new message
        nm.notify(last, new Notification.Builder(c, CHANNEL)
                .setSmallIcon(Icon.createWithResource(c, R.drawable.small))
                .setContentTitle((pet.isEmpty() ? "" : pet + ": ") + Wire.english(s.title()))
                .setContentText(Wire.english(s.detail())).setCategory(Notification.CATEGORY_MESSAGE)
                .setAutoCancel(true).build());
    }

    static void clear(Context c) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        nm.cancel(100);
        nm.cancel(101);
    }
}
