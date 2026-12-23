package id.pixelpet.nav;

import android.Manifest;
import android.annotation.SuppressLint;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothManager;
import android.bluetooth.BluetoothProfile;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import java.util.ArrayDeque;
import java.util.UUID;

/**
 * Sends lines to PixelPet over the link Mi Fitness already has with the band.
 * It never opens a link of its own: without Mi Fitness connected it only reports so.
 */
@SuppressLint("MissingPermission")
final class Band extends BluetoothGattCallback {
    private static final UUID WRITE = UUID.fromString("00000016-0000-3512-2118-0009af100700");
    private static final UUID READ = UUID.fromString("00000017-0000-3512-2118-0009af100700");
    private static final long WATCH_MS = 15000;
    private static final long REPEAT_MS = 8000, STUCK_MS = 10000;
    private static Band only;

    private final Context c;
    private final Handler h = new Handler(Looper.getMainLooper());
    private final ArrayDeque<byte[]> queue = new ArrayDeque<>();
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic out, in;
    private final ArrayDeque<byte[]> receipts = new ArrayDeque<>();
    private boolean busy;
    private int mtu = 23, handle = 0x80, sent;
    private long since;
    private final String[] next = new String[3];           // not sent yet: directions, song, weather
    private final Wire.Reader reader = new Wire.Reader();
    private boolean screen, service;                       // who wants to hear the band
    private String line, song;                             // directions are repeated until stop()
    private int slot;
    private String sending;
    private final Runnable repeat = this::again;
    private final Runnable close = this::shut;
    private final Runnable watch = this::watch;

    private Band(Context c) {
        this.c = c.getApplicationContext();
        IntentFilter f = new IntentFilter(BluetoothAdapter.ACTION_STATE_CHANGED);
        f.addAction(BluetoothDevice.ACTION_ACL_CONNECTED);
        f.addAction(BluetoothDevice.ACTION_ACL_DISCONNECTED);
        f.addAction(Intent.ACTION_USER_PRESENT);
        this.c.registerReceiver(changes, f);
    }

    /**
     * Switching Bluetooth off ends every link without telling onConnectionStateChange, and a
     * link from before never works again. So a dead link is dropped here, and a new one made
     * once Mi Fitness has logged in to the band.
     */
    private final BroadcastReceiver changes = new BroadcastReceiver() {
        @Override public void onReceive(Context x, Intent i) {
            String what = String.valueOf(i.getAction());
            if (what.equals(Intent.ACTION_USER_PRESENT)) { again(1000); return; }
            if (what.equals(BluetoothAdapter.ACTION_STATE_CHANGED)) {
                int state = i.getIntExtra(BluetoothAdapter.EXTRA_STATE, 0);
                if (state == BluetoothAdapter.STATE_TURNING_OFF || state == BluetoothAdapter.STATE_OFF) { shut(); say("Bluetooth is off."); }
                return;
            }
            BluetoothDevice d = i.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE);
            if (!allowed(c) || d == null || d.getName() == null || !d.getName().contains("Band 7")) return;
            shut();
            if (what.equals(BluetoothDevice.ACTION_ACL_CONNECTED)) { say("Band found, waiting for Mi Fitness..."); again(8000); }
            else say("Band not connected. Open Mi Fitness first.");
        }
    };

    static Band of(Context c) { if (only == null) only = new Band(c); return only; }

    static boolean allowed(Context c) {
        return Build.VERSION.SDK_INT < 31 || c.checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED;
    }

    /** Shows this line and keeps repeating it, so the band can tell silence from a lost phone. */
    void show(String text) {
        line = text;
        h.removeCallbacks(close);
        h.removeCallbacks(repeat);
        again();
    }

    void stop() {
        if (line == null) return;
        line = null;
        h.removeCallbacks(repeat);
        push(0, Wire.IDLE);
        rest();
    }

    /** Listening costs next to nothing: it shares the link and only the band talks. */
    void listen(boolean fromScreen, boolean on) {
        if (fromScreen) screen = on; else service = on;
        h.removeCallbacks(watch);
        if (on) { h.removeCallbacks(close); if (gatt == null) open(); h.postDelayed(watch, WATCH_MS); } else rest();
    }

    /** The directions on the band now, or nothing. */
    String showing() { return line == null ? "" : line; }

    void tellSky() { Sky.line(c, s -> { if (gatt != null) push(2, s); }); }

    boolean linked() { return gatt != null && out != null; }

    /** Mi Fitness is back in touch with the band, or the phone was picked up. */
    void again(long wait) { h.postDelayed(() -> { if (gatt == null && (screen || service || line != null || song != null)) open(); }, wait); }

    private void rest() {
        h.removeCallbacks(close);
        if (line == null && song == null && !screen && !service) h.postDelayed(close, 3000);
    }

    /**
     * Sends a new song once. After that the band asks for it whenever PixelPet is open, so
     * nothing is sent while nobody looks. Until the first such question it is repeated.
     */
    void song(String text) {
        if (java.util.Objects.equals(text, song)) return;
        song = text;
        h.removeCallbacks(watch);
        h.removeCallbacks(close);
        push(1, text == null ? "M|0" : text);
        if (text == null) rest(); else h.postDelayed(watch, WATCH_MS);
    }

    private void watch() {
        if (song == null && !screen && !service) return;
        if (song != null && !Sender.prefs(c).getBoolean("hears", false)) push(1, song);
        else if (gatt == null) open();                       // the band was out of reach: listen again
        h.postDelayed(watch, WATCH_MS);
    }

    @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic ch) {
        byte[] v = ch.getValue();
        h.post(() -> {
            if (g != gatt) return;
            String text = reader.feed(v);
            if (reader.receipt != null) { receipts.add(reader.receipt); pump(); }
            if (text == null) return;
            if (!Sender.prefs(c).getBoolean("hears", false)) Sender.prefs(c).edit().putBoolean("hears", true).apply();
            Log.i("PixelPetNav", "Band: " + text.split("\\|", 2)[0]);
            if (text.equals("V") && line != null) push(0, line);
            else if (text.equals("H")) {
                if (song != null) push(1, song);
                Sky.line(c, s -> push(2, s));
            } else PetStore.hear(c, text);
        });
    }

    private void again() {
        if (line == null) return;
        push(0, line);
        h.postDelayed(repeat, REPEAT_MS);
    }

    private void push(int kind, String text) {
        next[kind] = text;
        if (gatt != null && out == null && System.currentTimeMillis() - since > STUCK_MS) shut();
        if (gatt != null && busy && System.currentTimeMillis() - since > STUCK_MS) shut();
        if (gatt == null) open(); else pump();
    }

    private void open() {
        if (!allowed(c)) { say("Bluetooth is not allowed yet."); return; }
        BluetoothManager m = c.getSystemService(BluetoothManager.class);
        if (m.getAdapter() == null || !m.getAdapter().isEnabled()) { say("Bluetooth is off."); return; }
        for (BluetoothDevice d : m.getConnectedDevices(BluetoothProfile.GATT)) {
            String name = d.getName();
            if (name == null || !name.contains("Band 7")) continue;
            say("Connecting to the band...");
            since = System.currentTimeMillis();
            gatt = d.connectGatt(c, false, this, BluetoothDevice.TRANSPORT_LE);
            return;
        }
        say("Band not connected. Open Mi Fitness first.");
    }

    private int refused;

    private void shut() {
        refused = 0;
        BluetoothGatt g = gatt;
        gatt = null; out = null; in = null; busy = false; next[2] = null;
        queue.clear();
        receipts.clear();
        if (g != null) { try { g.disconnect(); g.close(); } catch (RuntimeException e) { Log.w("PixelPetNav", e); } }
    }

    private void pump() {
        if (gatt == null || out == null || busy) return;
        if (!receipts.isEmpty() && in != null) {
            in.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_NO_RESPONSE);
            in.setValue(receipts.peek());
            busy = gatt.writeCharacteristic(in);
            if (busy) { receipts.poll(); since = System.currentTimeMillis(); return; }
            if (++refused < 20) { h.postDelayed(this::pump, 50); return; }
            receipts.clear();                                // the band goes on without them, only slower
        }
        if (queue.isEmpty()) {
            slot = next[0] != null ? 0 : next[1] != null ? 1 : 2;
            if (next[slot] == null) return;
            sending = next[slot];
            handle = 0x80 | (handle + 1 & 0x7f);
            queue.addAll(Wire.chunks(Wire.message(sending), handle, mtu));
            next[slot] = null;
        }
        byte[] b = queue.poll();
        out.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_NO_RESPONSE);
        out.setValue(b);
        busy = true;
        since = System.currentTimeMillis();
        if (gatt.writeCharacteristic(out)) { refused = 0; return; }
        busy = false;                                        // the radio is busy: start this message over
        queue.clear();
        if (next[slot] == null) next[slot] = sending;
        if (++refused < 20) { h.postDelayed(this::pump, 300); return; }
        String[] keep = next.clone();                        // six seconds of that is a dead link
        shut();
        System.arraycopy(keep, 0, next, 0, keep.length);
        open();
    }

    @Override public void onConnectionStateChange(BluetoothGatt g, int status, int state) {
        h.post(() -> {
            if (g != gatt) return;
            if (state == BluetoothProfile.STATE_CONNECTED) g.discoverServices();
            else { shut(); say("Lost the band (" + status + ")."); }
        });
    }

    @Override public void onServicesDiscovered(BluetoothGatt g, int status) {
        h.post(() -> {
            if (g != gatt) return;
            BluetoothGattCharacteristic found = null;
            for (BluetoothGattService s : g.getServices()) if (s.getCharacteristic(WRITE) != null) found = s.getCharacteristic(WRITE);
            if (found == null) { shut(); say("The band has no message channel (" + status + ")."); return; }
            BluetoothGattCharacteristic ready = found;
            in = found.getService().getCharacteristic(READ);
            // Mi Fitness has already switched these messages on; this only lets us listen too.
            if (in != null) g.setCharacteristicNotification(in, true);
            Runnable go = () -> { if (g == gatt && out == null) { out = ready; pump(); } };
            g.requestMtu(247);                               // answered at once with the size already agreed
            h.postDelayed(go, 1500);
            start = go;
        });
    }

    private Runnable start;

    @Override public void onMtuChanged(BluetoothGatt g, int size, int status) {
        h.post(() -> {
            if (g != gatt) return;
            if (status == BluetoothGatt.GATT_SUCCESS) mtu = Math.min(size, 247);
            if (start != null) start.run();
        });
    }

    @Override public void onCharacteristicWrite(BluetoothGatt g, BluetoothGattCharacteristic ch, int status) {
        h.post(() -> {
            if (g != gatt) return;
            busy = false;
            if (status != BluetoothGatt.GATT_SUCCESS) { shut(); say("The band refused a message (" + status + ")."); return; }
            refused = 0;
            if (ch == out && queue.isEmpty()) say("Sent to the band: " + ++sent + ", mtu " + mtu + ".");
            pump();
        });
    }

    private void say(String s) {
        Log.i("PixelPetNav", s);
        Sender.prefs(c).edit().putString("band", s).apply();
    }
}
