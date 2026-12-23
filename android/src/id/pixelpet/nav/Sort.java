package id.pixelpet.nav;

/** Turns the weather of the phone into the seven kinds PixelPet knows. Plain Java, tested off the phone. */
final class Sort {
    static final int NONE = 0, SUNNY = 1, CLOUDY = 3, RAIN = 4, STORM = 5, SNOW = 6, FOG = 7;   // 2 is hot: the band decides that
    /** By the icon numbers 0 to 47 of The Weather Channel, which Samsung's app passes on. */
    private static final int[] TWC = {5, 5, 5, 5, 5, 6, 6, 6, 4, 4, 4, 4, 4, 6, 6, 6, 6, 5, 6, 7, 7, 7, 7, 3, 3, 3, 3, 3, 3, 3, 3, 1, 1, 1, 1, 5, 1, 5, 5, 4, 4, 6, 6, 6, 0, 4, 6, 5};
    private static final String[][] WORDS = {{"thunder", "storm", "badai", "petir", "guntur"}, {"snow", "sleet", "flurr", "salju"}, {"rain", "shower", "drizzle", "hujan", "gerimis"},
            {"fog", "haz", "mist", "smoke", "kabut", "asap"}, {"cloud", "overcast", "wind", "awan", "mendung", "angin"}, {"sun", "clear", "fair", "cerah"}};
    private static final int[] KIND = {STORM, SNOW, RAIN, FOG, CLOUDY, SUNNY};

    static int kind(String provider, int icon, String text) {
        if ("TWC".equals(provider) && icon >= 0 && icon < TWC.length && TWC[icon] > 0) return TWC[icon];
        String t = text == null ? "" : text.toLowerCase();
        for (int i = 0; i < WORDS.length; i++) for (String w : WORDS[i]) if (t.contains(w)) return KIND[i];
        return NONE;
    }

    /** W|kind|now|high|minutes old|town|sunset|kind,high,low;... or W|0 for: use your own. */
    static String line(int kind, long now, long high, long old, String town, String sunset, String days) {
        return kind == NONE ? "W|0" : "W|" + kind + "|" + now + "|" + high + "|" + Math.max(0, old) + "|" + Wire.clean(town, 20) + "|" + sunset + "|" + days;
    }
}
