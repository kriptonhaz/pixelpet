package id.pixelpet.nav;

import android.app.Notification;
import android.content.Context;
import android.content.res.Resources;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.Icon;
import java.util.ArrayList;
import java.util.List;

/**
 * Maps only shows the direction as a picture. This compares that picture with the
 * arrows inside the installed Maps app, drawn on this phone, and names the match.
 */
final class Arrow {
    private static final int N = 32;
    private static final double SURE = 0.80, APART = 0.04;
    private static final String[][] NAMES = {
            {"turn_normal_left", "Belok kiri"}, {"turn_normal_right", "Belok kanan"},
            {"turn_slight_left", "Agak ke kiri"}, {"turn_slight_right", "Agak ke kanan"},
            {"turn_sharp_left", "Belok tajam kiri"}, {"turn_sharp_right", "Belok tajam kanan"},
            {"u_turn_left", "Putar balik kiri"}, {"u_turn_right", "Putar balik kanan"},
            {"straight", "Lurus"}, {"name_change", "Lurus"}, {"depart", "Mulai jalan"},
            {"keep_left", "Ambil kiri"}, {"keep_right", "Ambil kanan"}, {"fork_left", "Ambil kiri"}, {"fork_right", "Ambil kanan"},
            {"merge", "Gabung jalur"}, {"merge_left", "Gabung jalur"}, {"merge_right", "Gabung jalur"},
            {"destination", "Sampai tujuan"}, {"destination_left", "Tujuan di kiri"}, {"destination_right", "Tujuan di kanan"}, {"destination_straight", "Sampai tujuan"},
            {"roundabout_enter_cw", "Bundaran"}, {"roundabout_enter_ccw", "Bundaran"}, {"roundabout_exit_cw", "Keluar bundaran"}, {"roundabout_exit_ccw", "Keluar bundaran"},
            {"roundabout_enter_and_exit_cw", "Bundaran"}, {"roundabout_enter_and_exit_ccw", "Bundaran"},
    };
    private static final String[][] RAMP = {{"keep_left", "Ambil kiri"}, {"keep_right", "Ambil kanan"}, {"slight_left", "Ambil kiri"}, {"slight_right", "Ambil kanan"},
            {"normal_left", "Belok kiri"}, {"normal_right", "Belok kanan"}, {"sharp_left", "Belok tajam kiri"}, {"sharp_right", "Belok tajam kanan"},
            {"u_turn_left", "Putar balik kiri"}, {"u_turn_right", "Putar balik kanan"}};
    private static final String[][] RING = {{"slight_left", "Bundaran, agak kiri"}, {"slight_right", "Bundaran, agak kanan"}, {"normal_left", "Bundaran, kiri"},
            {"normal_right", "Bundaran, kanan"}, {"sharp_left", "Bundaran, kiri tajam"}, {"sharp_right", "Bundaran, kanan tajam"},
            {"straight", "Bundaran, lurus"}, {"u_turn", "Bundaran, putar balik"}};

    private final List<String> labels = new ArrayList<>();
    private final List<int[]> shapes = new ArrayList<>();
    /** Best match of the last call, for the app's own screen. */
    String note = "";

    Arrow(Context c, String maps) {
        try {
            Context m = c.createPackageContext(maps, 0);
            for (String[] n : NAMES) add(m, maps, "maneuver_" + n[0], n[1]);
            for (String[] n : RAMP) for (String r : new String[]{"on", "off"}) add(m, maps, "maneuver_" + r + "_ramp_" + n[0], n[1]);
            for (String[] n : RING) for (String r : new String[]{"cw", "ccw"}) add(m, maps, "maneuver_roundabout_enter_and_exit_" + r + "_" + n[0], n[1]);
        } catch (Exception e) { note = "gambar Maps tidak terbaca"; }
    }

    int count() { return shapes.size(); }

    private void add(Context m, String maps, String name, String label) {
        try {
            Resources r = m.getResources();
            int id = r.getIdentifier(name, "drawable", maps);
            int[] s = id == 0 ? null : shape(m.getDrawable(id));
            if (s != null) { labels.add(label); shapes.add(s); }
        } catch (RuntimeException e) { /* this Maps version lacks it */ }
    }

    /** The direction in words, or "" when no arrow matches clearly. */
    String read(Context c, Notification n) {
        Icon icon = n.getLargeIcon();
        int[] s = null;
        try { s = icon == null ? null : shape(icon.loadDrawable(c)); } catch (RuntimeException e) { /* unreadable */ }
        if (s == null) { note = "tanpa panah"; return ""; }
        int best = -1;
        double top = 0;
        double[] score = new double[shapes.size()];
        for (int i = 0; i < score.length; i++) {
            score[i] = alike(s, shapes.get(i));
            if (score[i] > top + 1e-6) { top = score[i]; best = i; }
        }
        if (best < 0) { note = "0 gambar acuan"; return ""; }
        double rival = 0;
        String way = way(labels.get(best));
        for (int i = 0; i < score.length; i++) if (!way(labels.get(i)).equals(way)) rival = Math.max(rival, score[i]);
        note = labels.get(best) + " " + Math.round(top * 100) + "%, pesaing " + Math.round(rival * 100) + "%";
        return top >= SURE && top - rival >= APART ? labels.get(best) : "";
    }

    /** Labels that send the rider the same way may be confused with each other, others may not. */
    private static String way(String label) {
        String l = label.toLowerCase();
        return l.contains("putar") ? "u" + (l.contains("kiri") ? "l" : l.contains("kanan") ? "r" : "") : l.contains("kiri") ? "l" : l.contains("kanan") ? "r" : l.contains("bundaran") ? "b" : l;
    }

    private static double alike(int[] a, int[] b) {
        long off = 0, all = 0;
        for (int i = 0; i < a.length; i++) { off += Math.abs(a[i] - b[i]); all += Math.max(a[i], b[i]); }
        return all == 0 ? 0 : 1 - (double) off / all;
    }

    /** Alpha of the picture, cropped to its content and scaled to N x N without stretching. */
    private static int[] shape(Drawable d) {
        int big = 96, x0 = big, y0 = big, x1 = -1, y1 = -1;
        Bitmap b = Bitmap.createBitmap(big, big, Bitmap.Config.ARGB_8888);
        d = d.mutate();
        d.setBounds(0, 0, big, big);
        d.draw(new Canvas(b));
        int[] px = new int[big * big];
        b.getPixels(px, 0, big, 0, 0, big, big);
        for (int i = 0; i < px.length; i++) if ((px[i] >>> 24) > 40) {
            x0 = Math.min(x0, i % big); x1 = Math.max(x1, i % big); y0 = Math.min(y0, i / big); y1 = Math.max(y1, i / big);
        }
        if (x1 < 0) return null;
        int side = Math.max(x1 - x0, y1 - y0) + 1, ox = (x0 + x1 + 1 - side) / 2, oy = (y0 + y1 + 1 - side) / 2;
        int[] out = new int[N * N];
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
            int sum = 0, k = 0;
            for (int v = oy + y * side / N; v <= oy + ((y + 1) * side - 1) / N; v++) for (int u = ox + x * side / N; u <= ox + ((x + 1) * side - 1) / N; u++) {
                k++;
                if (u >= 0 && v >= 0 && u < big && v < big) sum += px[v * big + u] >>> 24;
            }
            out[y * N + x] = sum / k;
        }
        return out;
    }

    /** Matches every reference arrow against all others; used by the self check on a device. */
    String selfCheck() {
        StringBuilder bad = new StringBuilder();
        for (int i = 0; i < shapes.size(); i++) for (int j = i + 1; j < shapes.size(); j++) {
            double a = alike(shapes.get(i), shapes.get(j));
            if (!way(labels.get(i)).equals(way(labels.get(j))) && a > 1 - APART) bad.append(labels.get(i)).append(" = ").append(labels.get(j)).append(' ').append(Math.round(a * 100)).append("%\n");
        }
        return shapes.size() + " panah\n" + bad;
    }
}
