package id.pixelpet.nav;

import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;
import java.util.Calendar;

/** The pet under its sky, moving the way it does on the band. A tap only makes it react here. */
@SuppressLint("ViewConstructor")
final class PetScene extends View {
    private static final int FRAME = 300, FLOOR = 48, MID = 32;   // on the band's own grid, 192 wide
    private static final int[] LOOPS = {2, 2, 2, 2, 3, 4, 3, 2};
    private static final String[] TAPS = {"Hehe!", "That tickles!", "Hello, you!", "Play with me on the band!"}, ILLS = {"My wound hurts...", "I have a fever...", "Achoo! A cold..."};
    private final Paint p = new Paint(), ink = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Rect to = new Rect();
    private final RectF box = new RectF();
    private PetState s;
    private boolean live;
    private int frame, tap = -100, taps;
    private final Runnable tick = this::tick;

    PetScene(Context c) {
        super(c);
        p.setFilterBitmap(false);
        ink.setTypeface(Art.pixel);
        ink.setTextAlign(Paint.Align.CENTER);
    }

    void set(PetState s, boolean live) {
        this.s = s;
        this.live = live;
        setContentDescription(s == null ? "No pet yet" : s.name + ", " + words());
        invalidate();
    }

    @Override protected void onMeasure(int w, int h) { int n = MeasureSpec.getSize(w); setMeasuredDimension(n, n); }
    @Override protected void onAttachedToWindow() { super.onAttachedToWindow(); tick(); }
    @Override protected void onDetachedFromWindow() { removeCallbacks(tick); super.onDetachedFromWindow(); }
    @Override public void onVisibilityAggregated(boolean on) { super.onVisibilityAggregated(on); removeCallbacks(tick); if (on) tick(); }
    private void tick() { removeCallbacks(tick); frame++; invalidate(); if (isShown()) postDelayed(tick, FRAME); }

    @Override public boolean onTouchEvent(MotionEvent e) {
        if (e.getAction() == MotionEvent.ACTION_UP) performClick();
        return true;
    }
    @Override public boolean performClick() {
        super.performClick();
        performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        tap = frame;
        taps++;
        invalidate();
        return true;
    }

    static boolean dark() { int h = Calendar.getInstance().get(Calendar.HOUR_OF_DAY); return h < 7 || h >= 18; }

    /** What the pet says, in the same situations as on the band. */
    private String words() {
        if (s.died > 0) return s.slain.isEmpty() ? "Goodbye, " + s.name : "Fell to " + s.slain;
        if (s.stage == 0) return s.warm > 0 && live ? "Hatching " + s.warm + " s" : "Hatching soon!";
        if (live) switch (s.where) {
            case "battle": return "In a battle right now!";
            case "game": return "Playing a game!";
            case "nav": return "Showing the way!";
            default:
        }
        if (live) switch (s.act) {
            case "eat": return "Nom nom!";
            case "yum": return "Yum, love it!";
            case "refuse": return "No, thanks!";
            case "cure": return "Medicine time...";
            case "hatch": return "I hatched!";
            default:
        }
        switch (s.mood) {
            case "sleep": return "Zzz...";
            case "hungry": return "I'm hungry!";
            case "bored": return "Bored, let's walk!";
            case "happy": return "So happy!";
            case "sick": return ILLS[s.ill];
            case "walk": return s.done + " / " + s.goal + " steps";
            case "weak": return "I feel weak...";
            case "peckish": return "Tummy rumbles...";
            case "restless": return "Hmm, what to do?";
            default: return "Hello!";
        }
    }

    @Override protected void onDraw(Canvas c) {
        float u = getWidth() / 192f;
        int wx = s == null || s.wx == 0 ? 1 : s.wx, f = frame, odd = f % 2, since = f - tap;
        boolean still = wx < 4 || wx == 7;
        draw(c, "w" + wx + (dark() ? "n" : "d") + (still ? f >> 2 : f) % LOOPS[wx], 0, 0, 192, 192, u);
        float x = MID, y = FLOOR;
        String pic, look = "", prop = null;
        float px = 4, py = 30;
        boolean touched = since >= 0 && since < 6;
        if (s == null || s.stage == 0) {
            int rar = s == null ? 3 : Art.RARITY[s.sp];
            pic = "egg" + rar + (s != null && s.warm < 72 ? "_1" : "_0");
            if (touched || f % 8 < 2) x += odd == 1 ? 6 : -6;
        } else if (s.died > 0) pic = "grave";
        else {
            int id = s.formId();
            pic = "p" + id;
            String act = live ? s.act : "";
            if (touched) {
                look = "h"; y -= new int[]{0, 18, 26, 18, 0, 6}[since]; prop = "heart"; py = 46 - since * 5;
            } else if (act.equals("eat") || act.equals("yum") || act.equals("refuse") || act.equals("cure")) {
                look = act.equals("yum") ? "h" : act.equals("refuse") ? "b" : act.equals("cure") ? "s" : "";
                y += act.equals("refuse") ? 0 : odd * 3;
                if (act.equals("refuse")) x += odd == 1 ? 8 : -8;
                if (!s.item.isEmpty()) { prop = s.item; py = 112; }
            } else if (act.equals("trick") || act.equals("love") || act.equals("grow") || act.equals("hatch")) {
                look = "h"; y -= odd * 7;
                if (!act.equals("trick")) { prop = "heart"; py = 46 - f % 6 * 3; }
            } else switch (s.mood) {
                case "walk": { int k = f % 12; x = 14 + (k < 6 ? k : 12 - k) * 6; y -= odd * 4; break; }
                case "sick": look = "s"; prop = "drop"; py = 34 + f % 6 * 3; x += f % 6 == 0 ? 2 : 0; break;
                case "sleep": look = "b"; prop = "zzz"; py = 30 - (f >> 1) % 3 * 4; break;
                case "hungry": case "bored": look = "s"; y += f % 4 < 2 ? 0 : 2; break;
                default:
                    if (s.mood.equals("happy") && f % 12 < 4) { look = "h"; y -= odd * 7; } else if (f % 10 == 9) look = "b"; else if (f % 4 == 1) y += 1;
                    x += new int[]{0, 0, 7, 7, 0, 0, -7, -7}[(f >> 2) % 8];
            }
        }
        draw(c, pic, x, y, 128, 128, u);
        if (!look.isEmpty()) { int[] e = Art.EYES[s.formId()]; draw(c, "e" + s.formId() + look, x + e[0], y + e[1], e[2], e[3], u); }
        if (prop != null) draw(c, prop, px, py, 50, 50, u);
        say(c, s == null ? "Open PixelPet on your band!" : touched && s.stage > 0 && s.died == 0 ? TAPS[taps % TAPS.length] : words(), u);
    }

    private void draw(Canvas c, String name, float x, float y, float w, float h, float u) {
        Bitmap b = Art.get(getContext(), name);
        to.set(Math.round(x * u), Math.round(y * u), Math.round((x + w) * u), Math.round((y + h) * u));
        c.drawBitmap(b, null, to, p);
    }

    /** A paper bubble above the pet, like the message box in battles on the band. */
    private void say(Canvas c, String text, float u) {
        ink.setTextSize(11.5f * u);
        float w = ink.measureText(text) + 16 * u, mid = 96 * u, top = 22 * u, bottom = top + 21 * u, r = 7 * u;
        box.set(mid - w / 2, top, mid + w / 2, bottom);
        ink.setColor(0xff303048);
        c.drawRoundRect(box.left - 1.6f * u, box.top - 1.6f * u, box.right + 1.6f * u, box.bottom + 1.6f * u, r + 1.6f * u, r + 1.6f * u, ink);
        ink.setColor(0xfffaf8e4);
        c.drawRoundRect(box, r, r, ink);
        ink.setColor(0xff303048);
        c.drawText(text, mid, (top + bottom) / 2 - (ink.ascent() + ink.descent()) / 2, ink);
    }
}
