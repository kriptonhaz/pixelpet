"""Authenticate to a Xiaomi Smart Band 7 over BLE and read basic info.

Protocol follows the community-documented Huami 2021 chunked protocol.
The key is read from .auth_key and is never printed.
"""
import asyncio
import secrets
import struct
import sys
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY_FILE = Path(__file__).with_name(".auth_key")
ADDRESS_FILE = Path(__file__).with_name(".band_address")   # one line, e.g. AA:BB:CC:DD:EE:FF
ADDRESS = ADDRESS_FILE.read_text().strip().upper() if ADDRESS_FILE.exists() else ""
CHUNK_WRITE = "00000016-0000-3512-2118-0009af100700"
CHUNK_READ = "00000017-0000-3512-2118-0009af100700"
EP_AUTH = 0x0082

# --- NIST B-163 (binary curve, a = 1) ---
POLY = (1 << 163) | 0xC9
B = 0x020A601907B8C953CA1481EB10512F78744A3205FD
G = (0x03F0EBA16286A2D57EA0991168D4994637E8343E36,
     0x00D51FBC6C71A0094FA2CDD545B11C5C0C797324F1)
N = 0x040000000000000000000292FE77E70C12A4234C33


def fmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a >> 163:
            a ^= POLY
    return r


def finv(a):
    u, v, g1, g2 = a, POLY, 1, 0
    while u != 1:
        j = u.bit_length() - v.bit_length()
        if j < 0:
            u, v, g1, g2, j = v, u, g2, g1, -j
        u ^= v << j
        g1 ^= g2 << j
    return g1


def on_curve(p):
    x, y = p
    x2 = fmul(x, x)
    return fmul(y, y) ^ fmul(x, y) == fmul(x2, x) ^ x2 ^ B


def add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    (x1, y1), (x2, y2) = p, q
    if x1 == x2:
        if y1 != y2 or x1 == 0:
            return None
        lam = x1 ^ fmul(y1, finv(x1))
        x3 = fmul(lam, lam) ^ lam ^ 1
        return x3, fmul(x1, x1) ^ fmul(lam ^ 1, x3)
    lam = fmul(y1 ^ y2, finv(x1 ^ x2))
    x3 = fmul(lam, lam) ^ lam ^ x1 ^ x2 ^ 1
    return x3, fmul(lam, x1 ^ x3) ^ x3 ^ y1


def mul(k, p):
    r = None
    while k:
        if k & 1:
            r = add(r, p)
        p = add(p, p)
        k >>= 1
    return r


def encode_point(p):
    return p[0].to_bytes(24, "little") + p[1].to_bytes(24, "little")


def decode_point(b):
    return int.from_bytes(b[:24], "little"), int.from_bytes(b[24:48], "little")


def aes(key, data):
    e = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
    return e.update(data) + e.finalize()


# --- chunked transport (sends plaintext, receives plaintext or encrypted) ---
def make_chunks(endpoint, data, handle, mtu):
    out, pos, count = [], 0, 0
    while pos < len(data):
        head = struct.pack("<IH", len(data), endpoint) if count == 0 else b""
        part = data[pos:pos + mtu - 3 - 5 - len(head)]
        pos += len(part)
        flags = (1 if count == 0 else 0) | (6 if pos == len(data) else 0)
        out.append(bytes([3, flags, 0, handle, count]) + head + part)
        count += 1
    return out


class Reassembler:
    def __init__(self):
        self.buf, self.endpoint, self.length, self.key = b"", None, 0, None

    def feed(self, d):
        """Return (endpoint, payload) when complete, otherwise None."""
        if len(d) < 5 or d[0] != 3:
            return None
        body = d[5:]
        if d[1] & 1:
            self.length, self.endpoint = struct.unpack("<IH", body[:6])
            self.buf, body = b"", body[6:]
        self.buf += body
        if d[1] & 2:
            buf = self.buf
            if d[1] & 8:
                if not self.key or not buf or len(buf) % 16:
                    return None
                k = bytes(b ^ d[3] for b in self.key)
                dec = Cipher(algorithms.AES(k), modes.ECB()).decryptor()
                buf = dec.update(buf) + dec.finalize()
            return self.endpoint, buf[:self.length]
        return None


class Band:
    def __init__(self, client):
        self.c, self.handle, self.rx, self.q = client, 0, Reassembler(), asyncio.Queue()
        self.acks = set()

    def _notify(self, _, data):
        data = bytes(data)
        msg = self.rx.feed(data)
        if len(data) >= 5 and data[0] == 3 and data[1] & 4:
            t = asyncio.ensure_future(self.c.write_gatt_char(
                CHUNK_READ, bytes([4, 0, data[3], 1, data[4]]), response=False))
            self.acks.add(t)
            t.add_done_callback(self.acks.discard)
        if msg:
            self.q.put_nowait(msg)

    async def send(self, endpoint, data):
        self.handle = (self.handle + 1) & 0xFF
        for chunk in make_chunks(endpoint, data, self.handle, self.c.mtu_size):
            await self.c.write_gatt_char(CHUNK_WRITE, chunk, response=False)

    async def auth_reply(self, step):
        while True:
            ep, p = await asyncio.wait_for(self.q.get(), 10)
            if ep == EP_AUTH and len(p) >= 3 and p[0] == 0x10 and p[1] == step:
                if p[2] != 1:
                    raise RuntimeError(f"auth step {step} rejected, status 0x{p[2]:02x}")
                return p[3:]

    async def login(self, key):
        await self.c.start_notify(CHUNK_READ, self._notify)
        priv = secrets.randbelow(N - 1) + 1
        await self.send(EP_AUTH, b"\x04\x02\x00\x02" + encode_point(mul(priv, G)))
        r = await self.auth_reply(4)
        nonce, remote = r[:16], decode_point(r[16:64])
        if len(r) < 64 or not on_curve(remote):
            raise RuntimeError("band sent an invalid public key")
        shared = mul(priv, remote)[0].to_bytes(24, "little")
        self.session = bytes(a ^ b for a, b in zip(shared[8:24], key))
        await self.send(EP_AUTH, b"\x05" + aes(key, nonce) + aes(self.session, nonce))
        await self.auth_reply(5)
        self.rx.key = self.session


def selftest():
    assert on_curve(G) and mul(N, G) is None
    a, b = secrets.randbelow(N - 1) + 1, secrets.randbelow(N - 1) + 1
    pa = mul(a, G)
    assert mul(a, mul(b, G)) == mul(b, pa) and decode_point(encode_point(pa)) == pa
    msg, rx, got = secrets.token_bytes(52), Reassembler(), None
    for ch in make_chunks(EP_AUTH, msg, 1, 23):
        assert len(ch) <= 20
        got = rx.feed(ch)
    assert got == (EP_AUTH, msg)
    print("selftest ok")


async def find_band():
    """Find the band, including when macOS already holds a connection to it.

    A connected band stops advertising, so a scan alone would miss it.
    """
    if not ADDRESS:
        raise SystemExit("put the band's Bluetooth address in .band_address first")
    from bleak import BleakScanner
    from bleak.backends.device import BLEDevice
    from CoreBluetooth import CBUUID
    scanner = BleakScanner()
    manager = scanner._backend._manager  # no public bleak API for this
    suffix = ADDRESS.replace(":", "")[-4:]
    held = manager.central_manager.retrieveConnectedPeripheralsWithServices_(
        [CBUUID.UUIDWithString_("FEE0")])
    for p in held:
        if str(p.name() or "").endswith(suffix):
            return BLEDevice(p.identifier().UUIDString(), str(p.name()), (p, manager))
    dev = await BleakScanner.find_device_by_address(ADDRESS, timeout=15, cb={"use_bdaddr": True})
    if not dev:
        raise SystemExit("band not found: is it nearby and the phone's Bluetooth off?")
    return dev


async def main():
    from bleak import BleakClient
    key = bytes.fromhex(KEY_FILE.read_text().strip())
    if len(key) != 16:
        raise SystemExit("auth key must be 32 hex characters")
    dev = await find_band()
    async with BleakClient(dev, timeout=15) as c:
        print("connected, mtu", c.mtu_size)
        band = Band(c)
        await band.login(key)
        print("AUTHENTICATED")
        for label, uuid in (("firmware", "2a28"), ("hardware", "2a27")):
            v = await c.read_gatt_char(f"0000{uuid}-0000-1000-8000-00805f9b34fb")
            print(f"{label}: {bytes(v).decode(errors='replace')}")
        v = await c.read_gatt_char("00002a19-0000-1000-8000-00805f9b34fb")
        print(f"battery: {v[0]}%")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        asyncio.run(asyncio.wait_for(main(), 50))
