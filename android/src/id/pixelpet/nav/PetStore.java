package id.pixelpet.nav;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.ArrayList;
import java.util.List;

/** Keeps the last words of the band about the pet, so there is something to show while the band is away. */
final class PetStore {
    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("pet", Context.MODE_PRIVATE); }

    static void hear(Context c, String line) {
        SharedPreferences p = prefs(c);
        PetState s = PetState.read(line);
        if (s != null) {
            p.edit().putString("pet", line).putLong("at", System.currentTimeMillis()).apply();
            if (s.stage > 0 && !s.name.equals(Sender.prefs(c).getString("name", ""))) Sender.prefs(c).edit().putString("name", s.name).apply();
        } else if (PetState.book(line)) {
            if (!line.equals(p.getString("book", ""))) p.edit().putString("book", line).apply();
        } else if (line.equals("L|0|0")) {
            if (p.getInt("past", 0) != 0) p.edit().putInt("past", 0).apply();
        } else if (PetState.past(line)) {
            String[] f = line.split("\\|", -1);
            int i = Integer.parseInt(f[1]), n = Integer.parseInt(f[2]);
            if (i < n && (n != p.getInt("past", 0) || !line.equals(p.getString("past" + i, "")))) p.edit().putString("past" + i, line).putInt("past", n).apply();
        }
    }

    static PetState pet(Context c) { return PetState.read(prefs(c).getString("pet", null)); }
    static long at(Context c) { return prefs(c).getLong("at", 0); }
    static boolean live(Context c, PetState s) { return s != null && System.currentTimeMillis() - at(c) < s.lasts(); }
    static String wild(Context c) { return prefs(c).getString("book", "B|" + "0".repeat(64) + "|" + "0".repeat(80)).split("\\|")[1]; }
    static String forms(Context c) { return prefs(c).getString("book", "B|" + "0".repeat(64) + "|" + "0".repeat(80)).split("\\|")[2]; }

    /** Newest first. */
    static List<String[]> past(Context c) {
        List<String[]> out = new ArrayList<>();
        for (int i = prefs(c).getInt("past", 0) - 1; i >= 0; i--) {
            String line = prefs(c).getString("past" + i, "");
            if (PetState.past(line)) out.add(line.split("\\|", -1));
        }
        return out;
    }
}
