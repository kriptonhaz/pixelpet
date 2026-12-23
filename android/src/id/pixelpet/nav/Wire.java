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

    /** What the band asked for in this packet: 'V' directions, 'H' the song, 0 nothing. */
    static char asks(byte[] packet) {
        String s = new String(packet, StandardCharsets.ISO_8859_1);
        return s.contains("PP1|V~") ? 'V' : s.contains("PP1|H~") ? 'H' : 0;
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
