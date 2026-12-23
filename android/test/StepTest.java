package id.pixelpet.nav;

import java.util.Arrays;

public class StepTest {
    static void eq(Object a, Object b) { if (!a.equals(b)) throw new AssertionError("got <" + a + "> want <" + b + ">"); }
    static String r(String... l) { Step s = Step.read(Arrays.asList(l)); return s == null ? "null" : s.title() + " / " + s.detail(); }

    public static void main(String[] x) {
        eq(r("200 m", "Belok kiri ke Jl. Sudirman"), "Belok kiri / 200 m lagi · Jl. Sudirman");
        eq(r("200 m · Belok kanan ke Jalan Raya Bogor", "12 mnt · 4,5 km · 10.30"), "Belok kanan / 200 m lagi · Jalan Raya Bogor");
        eq(r("1,2 km", "Lurus di Jl. Melati"), "Lurus / 1,2 km lagi · Jl. Melati");
        eq(r("1.200 m", "Putar balik"), "Putar balik / 1,2 km lagi");
        eq(r("50 m - Jl. Kenanga"), "Ikuti Maps / 50 m lagi · Jl. Kenanga");             // no direction: never invent one
        eq(r("300 m", "menuju Jl. Terusan Kiri Kanan"), "Ikuti Maps / 300 m lagi · Jl. Terusan Kiri Kanan");
        eq(r("80 m", "Tetap di kanan menuju Tol Jagorawi"), "Agak ke kanan / 80 m lagi · Tol Jagorawi");
        eq(r("100 m", "Ambil jalur kiri"), "Agak ke kiri / 100 m lagi");
        eq(r("150 m", "Di bundaran, ambil jalan keluar ke-2 ke Jl. Asia Afrika"), "Bundaran / 150 m lagi · Jl. Asia Afrika");
        eq(r("20 m", "Tujuan Anda berada di sebelah kiri"), "Sampai tujuan / 20 m lagi");
        eq(r("500 ft", "Turn left onto Main Road", "10 min • 4.5 km"), "Belok kiri / 152 m lagi · Main Road");
        eq(r("0.3 mi", "Slight right onto Hwy 1"), "Agak ke kanan / 483 m lagi · Hwy 1");
        eq(r("Membagikan lokasi ke Andi"), "null");
        eq(r("12 mnt · 4,5 km · 10.30"), "null");
        eq(r("Timeline aktif"), "null");
        eq(r("0 m", "Ke arah utara"), "Ikuti Maps / Ke arah utara");
        eq(Step.loose(Arrays.asList("toward Jl. T")).road, "Jl. T");

        eq(Wire.line(Step.read(Arrays.asList("200 m", "Belok kiri ke Jl. Sudirman"))), "N|L|200|Belok kiri|Jl. Sudirman");
        eq(Wire.line(Step.read(Arrays.asList("50 m - Jl. Caf\u00e9|~A"))), "N|X|50|Ikuti Maps|Jl. Cafe  A");
        String[][] ways = {{"Belok kanan", "R"}, {"Agak ke kanan", "SR"}, {"Ambil kiri", "SL"}, {"Belok tajam kiri", "HL"}, {"Putar balik kanan", "UR"}, {"Putar balik", "X"},
                {"Bundaran, kanan", "R"}, {"Bundaran, agak kiri", "SL"}, {"Bundaran, kiri tajam", "HL"}, {"Bundaran, lurus", "S"}, {"Bundaran, putar balik", "O"}, {"Bundaran", "O"},
                {"Keluar bundaran", "O"}, {"Gabung jalur", "S"}, {"Mulai jalan", "S"}, {"Tujuan di kiri", "D"}, {"Sampai tujuan", "D"}, {"", "X"}};
        for (String[] w : ways) eq(w[0] + Wire.arrow(w[0]), w[0] + w[1]);
        eq(Wire.song("Lagu | Baru~ \ud83c\udfb5", "Caf\u00e9"), "M|1|Lagu Baru|Caf\u00e9");
        eq(Wire.song("\u591c\u306b\u99c6\u3051\u308b", null), "M|1|\u591c\u306b\u99c6\u3051\u308b|");
        String far = new String(new char[80]).replace("\0", "\u591c");
        if (Wire.chunks(Wire.message(Wire.song(far, far)), 1, 247).size() != 1) throw new AssertionError("long song");
        eq("" + Wire.asks(Wire.message("H")) + Wire.asks(Wire.message("V")) + (int) Wire.asks(Wire.message("OK v0")), "HV0");
        StringBuilder hex = new StringBuilder();
        for (byte b : Wire.message("v0")) hex.append(String.format("%02x", b));
        eq(hex.toString(), "0101040014000000328b770000000000" + "5050317c76307e");      // exactly what the real band accepted
        for (int mtu : new int[]{23, 60, 247}) {                                         // same framing as band.py
            byte[] msg = Wire.message("N|L|200|Belok kiri|Jl. Sudirman");
            java.io.ByteArrayOutputStream o = new java.io.ByteArrayOutputStream();
            java.util.List<byte[]> cs = Wire.chunks(msg, 0x81, mtu);
            for (int i = 0; i < cs.size(); i++) {
                byte[] c = cs.get(i);
                if (c.length > mtu - 3 || c[0] != 3 || c[4] != i || (c[3] & 255) != 0x81 || c[1] != ((i == 0 ? 1 : 0) | (i == cs.size() - 1 ? 6 : 0))) throw new AssertionError("chunk " + i);
                int skip = i == 0 ? 11 : 5;
                if (i == 0 && (c[5] != msg.length || (c[9] & 255) != 0xA0)) throw new AssertionError("head");
                o.write(c, skip, c.length - skip);
            }
            eq(Arrays.toString(o.toByteArray()), Arrays.toString(msg));
        }

        Pace p = new Pace();
        StringBuilder buzz = new StringBuilder();
        for (int m = 900; m > 0; m -= 10) if (p.worth(step(m, "kiri ke Jl. A"))) buzz.append(m).append(' ');
        for (int m = 400; m > 0; m -= 10) if (p.worth(step(m, "kanan ke Jl. B"))) buzz.append(m).append(' ');
        for (int m = 400; m > 0; m -= 30) if (p.worth(step(m, "kanan ke Jl. B"))) buzz.append(m).append(' ');
        eq(buzz.toString(), "900 300 80 400 300 80 400 280 70 ");
        System.out.println("nav rules ok");
    }

    static Step step(int m, String t) { return Step.read(Arrays.asList(m + " m", "Belok " + t)); }
}
