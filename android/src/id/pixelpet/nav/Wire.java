package id.pixelpet.nav;

import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.List;

/** What PixelPet on the band understands, packed the way the band expects it. Plain Java, tested off the phone. */
final class Wire {
    static final int APP = 7834418, ENDPOINT = 0xA0;
    static final String IDLE = "I";

    /** N|arrow|metres|turn|road */
    static String line(Step s) {
        String turn = s.title();
        if (turn.startsWith("Bundaran")) turn = "Bundaran";      // the arrow shows which way out
        return "N|" + arrow(s.turn) + "|" + s.metres + "|" + clean(turn, 20) + "|" + clean(s.road, 36);
    }

    /** Name of the picture on the band; X is a question mark, so an unknown side is never drawn as a side. */
    static String arrow(String turn) {
        String t = turn.toLowerCase();
        if (t.isEmpty()) return "X";
        if (t.contains("tujuan")) return "D";
        String side = t.contains("kiri") ? "L" : t.contains("kanan") ? "R" : "";
        boolean ring = t.contains("bundaran");
        if (t.contains("putar")) return side.isEmpty() ? ring ? "O" : "X" : "U" + side;
        if (!side.isEmpty()) return (t.contains("tajam") ? "H" : t.contains("agak") || t.contains("ambil") ? "S" : "") + side;
        return ring && !t.contains("lurus") ? "O" : "S";
    }

    private static final String[][] WORDS = {{"Belok tajam kiri", "Sharp left"}, {"Belok tajam kanan", "Sharp right"}, {"Belok kiri", "Turn left"}, {"Belok kanan", "Turn right"},
            {"Agak ke kiri", "Slight left"}, {"Agak ke kanan", "Slight right"}, {"Ambil kiri", "Keep left"}, {"Ambil kanan", "Keep right"}, {"Putar balik kiri", "U-turn"}, {"Putar balik kanan", "U-turn"},
            {"Putar balik", "U-turn"}, {"Lurus", "Go straight"}, {"Mulai jalan", "Start"}, {"Gabung jalur", "Merge"}, {"Keluar bundaran", "Leave roundabout"}, {"Bundaran", "Roundabout"},
            {"Sampai tujuan", "Arrived"}, {"Tujuan di kiri", "On your left"}, {"Tujuan di kanan", "On your right"}, {"Ikuti Maps", "Follow Maps"}};

    /** For people to read. Turns are kept in Indonesian inside, which is also what the band expects. */
    static String english(String s) {
        for (String[] w : WORDS) if (s.startsWith(w[0])) { s = w[1] + s.substring(w[0].length()); break; }
        return s.replaceFirst("( k?m) lagi", "$1 left");
    }

    /** One byte per letter, without the characters that separate fields. */
    static String clean(String s, int max) {
        String t = Normalizer.normalize(s, Normalizer.Form.NFKD).replaceAll("\\p{M}", "").replaceAll("[|~]", " ").replaceAll("[^\\x20-\\x7e]", "").trim();
        return t.length() > max ? t.substring(0, max - 2).trim() + ".." : t;
    }

    /** M|1|title|artist. Letters of any script are kept, emoji are not. */
    static String song(String title, String artist) { return "M|1|" + trim(title, 36) + "|" + trim(artist, 24); }

    private static String trim(String s, int max) {
        String t = (s == null ? "" : s).replaceAll("[|~\\p{Cntrl}]", " ").replaceAll("[\\p{Cs}\\p{So}\\p{Cf}\\x{FE0F}\\x{10000}-\\x{10FFFF}]", "").replaceAll("\\s+", " ").trim();
        return t.length() > max ? t.substring(0, max - 2).trim() + ".." : t;
    }

    /**
     * Puts the packets of the band together again and finds our text in them:
     * V asks for directions, H for the song and the weather, P, B and L tell about the pet.
     */
    static final class Reader {
        private final ByteArrayOutputStream got = new ByteArrayOutputStream();
        private int handle = -1, next;
        private boolean ours;
        /** Receipt for the last packet, or null. Without one the band waits five seconds before it sends the next message. */
        byte[] receipt;

        /** Only PixelPet's own messages: everything else is for Mi Fitness to answer. */
        private static boolean from(byte[] b) {
            if (b.length < 23 || (b[9] & 0xff) != ENDPOINT || b[10] != 0) return false;
            for (int i = 0; i < 4; i++) if (b[19 + i] != (byte) (APP >>> 8 * i)) return false;
            return true;
        }

        /** The text once it is complete, otherwise null. Other traffic of the band gives null as well. */
        String feed(byte[] b) {
            receipt = null;
            if (b == null || b.length < 5 || b[0] != 3) return null;
            boolean first = (b[1] & 1) != 0, last = (b[1] & 2) != 0;
            if ((b[1] & 8) != 0) { handle = -1; return null; }                    // encrypted: for Mi Fitness only
            if (first) { got.reset(); handle = b[3]; next = b[4]; ours = from(b); }
            if (b[3] != handle || b[4] != next || got.size() > 4096) { handle = -1; return null; }
            next = (byte) (next + 1);
            if (ours && (b[1] & 4) != 0) receipt = new byte[]{4, 0, b[3], 1, b[4]};
            int skip = first ? 11 : 5;
            if (b.length > skip) got.write(b, skip, b.length - skip);
            if (!last) return null;
            handle = -1;
            String s = new String(got.toByteArray(), StandardCharsets.ISO_8859_1);
            int from = s.indexOf("PP1|"), to = s.indexOf('~', from);
            return from < 0 || to < 0 ? null : s.substring(from + 4, to);
        }
    }

    static byte[] message(String line) {
        byte[] text = ("PP1|" + line + "~").getBytes(StandardCharsets.UTF_8);
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        put(o, 1, 1); put(o, 1, 1); put(o, 4, 2); put(o, 20, 2); put(o, 0, 2); put(o, APP, 4); put(o, 0, 4);
        o.write(text, 0, text.length);
        return o.toByteArray();
    }

    static List<byte[]> chunks(byte[] data, int handle, int mtu) {
        List<byte[]> out = new ArrayList<>();
        for (int pos = 0, n = 0; pos < data.length; n++) {
            int len = Math.min(data.length - pos, mtu - 3 - 5 - (n == 0 ? 6 : 0));
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            put(o, 3, 1); put(o, (n == 0 ? 1 : 0) | (pos + len == data.length ? 6 : 0), 1); put(o, 0, 1); put(o, handle, 1); put(o, n, 1);
            if (n == 0) { put(o, data.length, 4); put(o, ENDPOINT, 2); }
            o.write(data, pos, len);
            out.add(o.toByteArray());
            pos += len;
        }
        return out;
    }

    private static void put(ByteArrayOutputStream o, int v, int bytes) { for (int i = 0; i < bytes; i++) o.write(v >>> 8 * i); }
}
