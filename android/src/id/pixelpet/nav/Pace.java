package id.pixelpet.nav;

/** Decides which updates are worth a buzz: every new instruction, then at 300 m and 80 m. */
final class Pace {
    private static final int[] MARKS = {300, 80};
    private String key;
    private int metres = -1;
    /** Whether the last update was a new instruction rather than a distance mark. */
    boolean fresh;

    boolean worth(Step s) {
        fresh = !s.key().equals(key);
        // The same road and turn again, but suddenly far away: the next one.
        if (!fresh && s.metres > metres + 150 && metres >= 0 && metres < 100) fresh = true;
        boolean close = false;
        if (!fresh && s.metres >= 0) for (int m : MARKS) close |= metres > m && s.metres <= m;
        key = s.key();
        if (s.metres >= 0) metres = s.metres; else if (fresh) metres = -1;
        return fresh || close;
    }

    void reset() { key = null; metres = -1; }
}
