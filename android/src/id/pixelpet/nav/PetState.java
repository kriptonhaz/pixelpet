package id.pixelpet.nav;

/** The pet as the band last described it. Only ever read here: the band alone decides. Plain Java, tested off the phone. */
final class PetState {
    String version, where, name, mood, act, item, slain;
    int stage, sp, form, lv, xp, need, hp, wins, done, goal, ill, wx, warm, steps;
    boolean night;
    long born, died;                                       // milliseconds

    /** Null when the line is not a sound description, so nothing odd is ever kept or drawn. */
    static PetState read(String line) {
        String[] f = line == null ? new String[0] : line.split("\\|", -1);
        if (f.length != 25 || !f[0].equals("P")) return null;
        PetState p = new PetState();
        try {
            p.version = f[1]; p.where = f[2]; p.name = f[6]; p.mood = f[12]; p.act = f[13]; p.item = f[14]; p.slain = f[22];
            p.stage = in(f[3], 0, 3); p.sp = in(f[4], 0, 7); p.form = in(f[5], 0, 9); p.lv = in(f[7], 1, 50);
            p.xp = in(f[8], 0, 100000); p.need = in(f[9], 0, 100000); p.hp = in(f[10], 0, 100); p.wins = in(f[11], 0, 9999999);
            p.done = in(f[15], 0, 100000); p.goal = in(f[16], 0, 100000); p.ill = in(f[17], 0, 2); p.night = in(f[18], 0, 1) == 1;
            p.born = Long.parseLong(f[19]) * 1000; p.wx = in(f[20], 0, 7); p.died = Long.parseLong(f[21]) * 1000;
            p.warm = in(f[23], 0, 1000); p.steps = in(f[24], 0, 1000000);
        } catch (NumberFormatException e) { return null; }
        return p;
    }

    private static int in(String s, int low, int high) {
        int n = (int) Double.parseDouble(s);
        if (n < low || n > high) throw new NumberFormatException(s);
        return n;
    }

    int formId() { return form == 9 ? 72 + sp : sp * 9 + form; }

    /** How long this description counts as live: the band is quiet during games, battles and directions. */
    long lasts() { return where.equals("bye") ? 0 : where.equals("home") ? 25000 : 240000; }

    /** B|64 monsters|80 pet forms, each 0 unknown, 1 met, 2 beaten or raised. */
    static boolean book(String line) { return line != null && line.matches("B\\|[012]{64}\\|[012]{80}"); }

    /** L|number|of|name|form|level|hours|wins|end: a pet of the past. */
    static boolean past(String line) { return line != null && line.matches("L\\|\\d{1,2}\\|\\d{1,2}\\|[^|]{1,20}\\|([0-7]?\\d)\\|\\d{1,2}\\|\\d{1,6}\\|\\d{1,7}\\|[^|]{0,20}"); }
}
