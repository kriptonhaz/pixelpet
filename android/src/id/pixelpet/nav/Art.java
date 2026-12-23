package id.pixelpet.nav;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Typeface;
import android.util.LruCache;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;

/** Pictures and names from the band app, put into this app by art.py. */
final class Art {
    static String[] FORMS, WILDS, SPECIES;
    static int[] RARITY, ELEMENT;                            // per species, per pet form
    static int[][] EYES, BEATS;                              // per pet form: x y w h; per element: what it beats
    static Typeface pixel;
    private static final LruCache<String, Bitmap> cache = new LruCache<>(260);

    static final String[] ELEMENTS = {"Normal", "Leaf", "Fire", "Water", "Earth", "Dark", "Light", "Royal"};
    static final int[] COLORS = {0xffb99a78, 0xff5cc46c, 0xfff0704c, 0xff58a8f0, 0xffc09a60, 0xff9a7ae0, 0xffe8cc60, 0xfff0a83c};

    static void load(Context c) {
        if (pixel != null) return;
        try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getAssets().open("tables.txt")))) {
            FORMS = r.readLine().split(" ");
            WILDS = r.readLine().split(" ");
            SPECIES = r.readLine().split(" ");
            RARITY = numbers(r.readLine().split(" "));
            ELEMENT = numbers(r.readLine().split(" "));
            EYES = rows(r.readLine());
            BEATS = rows(r.readLine());
        } catch (IOException e) { throw new IllegalStateException(e); }
        pixel = Typeface.createFromAsset(c.getAssets(), "pixel.ttf");
    }

    private static int[] numbers(String[] s) { int[] n = new int[s.length]; for (int i = 0; i < n.length; i++) n[i] = Integer.parseInt(s[i]); return n; }
    private static int[][] rows(String line) {
        String[] s = line.split(" ");
        int[][] out = new int[s.length][];
        for (int i = 0; i < s.length; i++) out[i] = s[i].equals("-") ? new int[0] : numbers(s[i].split(","));
        return out;
    }

    static Bitmap get(Context c, String name) {
        Bitmap b = cache.get(name);
        if (b != null) return b;
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inScaled = false;
        try (InputStream in = c.getAssets().open(name + ".png")) { b = BitmapFactory.decodeStream(in, null, o); } catch (IOException e) { b = Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888); }
        cache.put(name, b);
        return b;
    }
}
