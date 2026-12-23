package id.pixelpet.nav;

import android.content.ComponentName;
import android.content.Context;
import android.media.MediaMetadata;
import android.media.session.MediaController;
import android.media.session.MediaSessionManager;
import android.media.session.PlaybackState;
import android.os.Handler;
import android.os.Looper;
import java.util.ArrayList;
import java.util.List;

/** Follows what any player on the phone is playing. Uses the notification access already given. */
final class Songs {
    private final Context c;
    private final Handler h = new Handler(Looper.getMainLooper());
    private final MediaSessionManager m;
    private final ComponentName me;
    private final List<MediaController> on = new ArrayList<>();
    private final MediaSessionManager.OnActiveSessionsChangedListener list = this::follow;
    private final Runnable tell = this::tell;
    private final MediaController.Callback change = new MediaController.Callback() {
        @Override public void onPlaybackStateChanged(PlaybackState s) { soon(); }
        @Override public void onMetadataChanged(MediaMetadata d) { soon(); }
        @Override public void onSessionDestroyed() { soon(); }
    };

    Songs(Context c) {
        this.c = c;
        m = c.getSystemService(MediaSessionManager.class);
        me = new ComponentName(c, MapsListener.class);
    }

    void start() {
        try {
            m.addOnActiveSessionsChangedListener(list, me, h);
            follow(m.getActiveSessions(me));
        } catch (SecurityException e) { /* access was just taken away */ }
    }

    void stop() {
        m.removeOnActiveSessionsChangedListener(list);
        drop();
        h.removeCallbacks(tell);
        Band.of(c).song(null);
    }

    private void drop() {
        for (MediaController x : on) x.unregisterCallback(change);
        on.clear();
    }

    private void follow(List<MediaController> now) {
        drop();
        if (now != null) for (MediaController x : now) { x.registerCallback(change, h); on.add(x); }
        soon();
    }

    /** Players report a new song in several steps; wait for the last one. */
    void soon() {
        h.removeCallbacks(tell);
        h.postDelayed(tell, 700);
    }

    private void tell() {
        String text = null;
        if (Sender.prefs(c).getBoolean("on", true) && Sender.prefs(c).getBoolean("songs", true)) for (MediaController x : on) {
            PlaybackState s = x.getPlaybackState();
            MediaMetadata d = x.getMetadata();
            if (s == null || d == null || s.getState() != PlaybackState.STATE_PLAYING && s.getState() != PlaybackState.STATE_BUFFERING) continue;
            String title = first(d, MediaMetadata.METADATA_KEY_TITLE, MediaMetadata.METADATA_KEY_DISPLAY_TITLE);
            if (title.trim().isEmpty()) continue;
            text = Wire.song(title, first(d, MediaMetadata.METADATA_KEY_ARTIST, MediaMetadata.METADATA_KEY_ALBUM_ARTIST, MediaMetadata.METADATA_KEY_DISPLAY_SUBTITLE));
            break;
        }
        Band.of(c).song(text);
    }

    private static String first(MediaMetadata d, String... keys) {
        for (String k : keys) { CharSequence v = d.getText(k); if (v != null && v.length() > 0) return v.toString(); }
        return "";
    }
}
