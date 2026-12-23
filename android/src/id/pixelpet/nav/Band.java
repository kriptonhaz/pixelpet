package id.pixelpet.nav;

import android.Manifest;
import android.annotation.SuppressLint;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothManager;
import android.bluetooth.BluetoothProfile;
import android.content.Context;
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
    private BluetoothGattCharacteristic out;
    private boolean busy;
    private int mtu = 23, handle = 0x80, sent;
    private long since;
    private final String[] next = new String[2];           // not sent yet: directions, song
    private String line, song;                             // directions are repeated until stop()
    private int slot;
    private String sending;
    private final Runnable repeat = this::again;
    private final Runnable close = this::shut;
    private final Runnable watch = this::watch;

    private Band(Context c) { this.c = c.getApplicationContext(); }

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

    private void rest() {
        h.removeCallbacks(close);
        if (line == null && song == null) h.postDelayed(close, 3000);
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
        if (song == null) return;
        if (!Sender.prefs(c).getBoolean("hears", false)) push(1, song);
        else if (gatt == null) open();                       // the band was out of reach: listen again
        h.postDelayed(watch, WATCH_MS);
    }

    @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic ch) {
        byte[] v = ch.getValue();
        char ask = v == null ? 0 : Wire.asks(v);
        if (ask == 0) return;
        h.post(() -> {
            if (g != gatt) return;
            if (!Sender.prefs(c).getBoolean("hears", false)) Sender.prefs(c).edit().putBoolean("hears", true).apply();
            Log.i("PixelPetNav", "Jam bertanya: " + ask);
            if (ask == 'V' && line != null) push(0, line);
            if (ask == 'H' && song != null) push(1, song);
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
        if (!allowed(c)) { say("Izin Bluetooth belum diberikan."); return; }
        BluetoothManager m = c.getSystemService(BluetoothManager.class);
        if (m.getAdapter() == null || !m.getAdapter().isEnabled()) { say("Bluetooth HP mati."); return; }
        for (BluetoothDevice d : m.getConnectedDevices(BluetoothProfile.GATT)) {
            String name = d.getName();
            if (name == null || !name.contains("Band 7")) continue;
            say("Menghubungi jam...");
            since = System.currentTimeMillis();
            gatt = d.connectGatt(c, false, this, BluetoothDevice.TRANSPORT_LE);
            return;
        }
        say("Jam tidak tersambung. Buka Mi Fitness dulu.");
    }

    private void shut() {
        BluetoothGatt g = gatt;
        gatt = null; out = null; busy = false;
        queue.clear();
        if (g != null) { try { g.disconnect(); g.close(); } catch (RuntimeException e) { Log.w("PixelPetNav", e); } }
    }

    private void pump() {
        if (gatt == null || out == null || busy) return;
        if (queue.isEmpty()) {
            slot = next[0] != null ? 0 : 1;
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
        if (!gatt.writeCharacteristic(out)) {                // the radio is busy: start this message over
            busy = false;
            queue.clear();
            if (next[slot] == null) next[slot] = sending;
            h.postDelayed(this::pump, 300);
        }
    }

    @Override public void onConnectionStateChange(BluetoothGatt g, int status, int state) {
        h.post(() -> {
            if (g != gatt) return;
            if (state == BluetoothProfile.STATE_CONNECTED) g.discoverServices();
            else { shut(); say("Sambungan ke jam putus (" + status + ")."); }
        });
    }

    @Override public void onServicesDiscovered(BluetoothGatt g, int status) {
        h.post(() -> {
            if (g != gatt) return;
            BluetoothGattCharacteristic found = null;
            for (BluetoothGattService s : g.getServices()) if (s.getCharacteristic(WRITE) != null) found = s.getCharacteristic(WRITE);
            if (found == null) { shut(); say("Jam tidak punya saluran pesan (" + status + ")."); return; }
            BluetoothGattCharacteristic ready = found, in = found.getService().getCharacteristic(READ);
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
            if (status != BluetoothGatt.GATT_SUCCESS) { shut(); say("Jam menolak pesan (" + status + ")."); return; }
            if (queue.isEmpty()) say("Terkirim ke jam: " + ++sent + " pesan, mtu " + mtu + ".");
            pump();
        });
    }

    private void say(String s) {
        Log.i("PixelPetNav", s);
        Sender.prefs(c).edit().putString("band", s).apply();
    }
}
