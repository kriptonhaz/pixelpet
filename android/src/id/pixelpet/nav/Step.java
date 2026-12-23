package id.pixelpet.nav;

import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** One instruction read from the text of a Maps notification. Plain Java, tested off the phone. */
final class Step {
    static final String UNKNOWN = "";
    private static final Pattern DISTANCE = Pattern.compile(
            "^(?:dalam|setelah|in)?\\s*(\\d+(?:[.,]\\d+)?)\\s*(km|m|mi|ft|meter|kilometer)\\b\\.?", Pattern.CASE_INSENSITIVE);
    /** Trip totals such as "12 mnt · 4,5 km · 10.30" are not about the next turn. */
    private static final Pattern TRIP = Pattern.compile(
            "\\b\\d{1,2}[.:]\\d{2}\\b(?!\\s*(km|m|mi|ft)\\b)|\\b\\d+\\s*(mnt|menit|min|mins|minutes|jam|j|hr|h)\\b", Pattern.CASE_INSENSITIVE);
    private static final Object[][] TURNS = {
            {"(putar balik|balik arah|u-turn|u turn)", "Putar balik"},
            {"(bundaran|roundabout)", "Bundaran"},
            {"(tujuan|sampai di|anda (telah )?tiba|destination|arrived?)", "Sampai tujuan"},
            {"((agak|serong|sedikit)( ke)? kiri|(tetap|ambil jalur|jalur|lajur)( di| ke)?( sebelah)? kiri|(slight|keep|bear)( to the)? left)", "Agak ke kiri"},
            {"((agak|serong|sedikit)( ke)? kanan|(tetap|ambil jalur|jalur|lajur)( di| ke)?( sebelah)? kanan|(slight|keep|bear)( to the)? right)", "Agak ke kanan"},
            {"((belok|ke|arah)( tajam)?( ke)? kiri|(turn|sharp) (sharp )?left)", "Belok kiri"},
            {"((belok|ke|arah)( tajam)?( ke)? kanan|(turn|sharp) (sharp )?right)", "Belok kanan"},
            {"(lurus|jalan terus|terus (di|ke|lurus)|continue|straight|^head )", "Lurus"},
    };

    String turn = UNKNOWN;
    String road = "";
    int metres = -1;

    /** Returns null when the lines do not describe a turn. */
    static Step read(List<String> lines) {
        Step s = loose(lines);
        return s.metres < 0 && s.turn.isEmpty() ? null : s;
    }

    /** Whatever could be read, possibly only a road name. */
    static Step loose(List<String> lines) {
        Step s = new Step();
        for (String line : lines) {
            if (line == null || TRIP.matcher(line).find()) continue;
            for (String part : line.split("\\s+[·•|–—-]\\s+|\\n")) {
                String p = part.trim();
                Matcher m = DISTANCE.matcher(p);
                if (m.find()) {
                    if (s.metres < 0) s.metres = metres(m.group(1), m.group(2));
                    p = p.substring(m.end()).trim();
                }
                if (p.isEmpty()) continue;
                String found = turn(p);
                if (s.turn.isEmpty()) s.turn = found;
                String r = road(p, !found.isEmpty());
                if (s.road.isEmpty() && !r.isEmpty()) s.road = r;
            }
        }
        return s;
    }

    private static int metres(String number, String unit) {
        String u = unit.toLowerCase();
        boolean small = u.equals("m") || u.equals("meter") || u.equals("ft");
        // "1.200 m" groups thousands, "1,2 km" is a decimal
        double n = Double.parseDouble(small && number.matches("\\d+[.,]\\d{3}") ? number.replaceAll("[.,]", "") : number.replace(',', '.'));
        return (int) Math.round(u.startsWith("k") ? n * 1000 : u.equals("mi") ? n * 1609 : u.equals("ft") ? n * 0.3048 : n);
    }

    private static String turn(String text) {
        String t = text.toLowerCase();
        for (Object[] rule : TURNS) {
            if (Pattern.compile("(?<![\\p{L}])" + rule[0] + "(?![\\p{L}])").matcher(t).find()) return (String) rule[1];
        }
        return UNKNOWN;
    }

    private static String road(String text, boolean isInstruction) {
        if (text.matches("(?i)(ke arah|head) (utara|selatan|timur|barat|north|south|east|west).*")) return cut(text);
        for (String words : new String[]{"ke arah|menuju|masuk ke|memasuki|onto|towards?|ke", "di|on"}) {
            Matcher m = Pattern.compile("^(?:.*\\s)?(?:" + words + ")\\s+(?!kiri|kanan|sebelah|bundaran|the )(\\S.*)$", Pattern.CASE_INSENSITIVE).matcher(text);
            if (m.find()) return cut(m.group(1));
        }
        return isInstruction ? "" : cut(text);
    }

    private static String cut(String s) { return s.length() > 40 ? s.substring(0, 39).trim() + "…" : s; }

    String title() { return turn.isEmpty() ? "Ikuti Maps" : turn; }

    String detail() {
        String d = metres <= 0 ? "" : metres >= 1000 ? String.format(new java.util.Locale("id"), "%.1f km lagi", metres / 1000.0) : metres + " m lagi";
        return d + (d.isEmpty() || road.isEmpty() ? "" : " · ") + road;
    }

    String key() { return turn + "|" + road; }
}
