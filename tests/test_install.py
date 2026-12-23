"""Offline tests: package checks and the upload sequence against a fake band."""
import asyncio, io, struct, sys, unittest, zipfile, zlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import band, build, install


class FakeBand:
    mtu_size = 247
    def __init__(self, chunk=1000, drop=False, refuse=None):
        self.chunk, self.drop, self.refuse = chunk, drop, refuse
        self.got, self.seen, self.start, self.done = b"", 0, 0, False
    async def start_notify(self, _, cb): self.cb = cb
    async def stop_notify(self, _): pass
    async def write_gatt_char(self, uuid, d, response):
        if uuid == install.FW_DATA:
            assert len(d) <= self.mtu_size - 3
            if self.drop: self.drop = False; d = d[:-1]
            self.got += d; self.seen += 1
            block = min(self.chunk, self.size - self.start)
            if self.seen == -(-block // (self.mtu_size - 3)):
                self.start += block; self.seen = 0
                self.cb(None, b"\x10\xd4" + struct.pack("<I", len(self.got)))
            return
        op = d[0]
        if op == self.refuse: return self.cb(None, bytes([0x10, op, 0x47]))
        if op == 0xD2:
            _, kind, self.size, self.crc, chunk, _, _ = struct.unpack("<BBIIHBB", d)
            assert kind == 8 and chunk == self.chunk
        if op == 0xD5: assert zlib.crc32(self.got) == self.crc
        if op == 0xD6: self.done = True
        extra = b"\0" + struct.pack("<H", self.chunk) if op == 0xD0 else b""
        self.cb(None, bytes([0x10, op, 1]) + extra)


def zipped(**files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for n, v in files.items(): z.writestr(n.replace("__", "/"), v)
    return b.getvalue()


class T(unittest.TestCase):
    pkg = build.build("counter").read_bytes()
    def test_package_ok(self): self.assertEqual(install.check_package(self.pkg), 7834417)
    def test_refuses_bad(self):
        for bad in (b"junk", zipped(META__firmware="x"), zipped(x="y"), bytes(install.MAX_SIZE + 1)):
            with self.assertRaises(ValueError): install.check_package(bad)
    def test_upload(self):
        for chunk in (244, 1000, 4096):
            data = bytes(range(256)) * 11
            f = FakeBand(chunk); asyncio.run(install.upload(f, data, 0))
            self.assertTrue(f.done); self.assertEqual(f.got, data)
    def test_lost_bytes_abort(self):
        f = FakeBand(drop=True)
        with self.assertRaises(RuntimeError): asyncio.run(install.upload(f, bytes(700), 0))
        self.assertFalse(f.done)
    def test_refusal(self):
        with self.assertRaisesRegex(RuntimeError, "free space"):
            asyncio.run(install.upload(FakeBand(refuse=0xD3), bytes(700), 0))
    def test_encrypted_receive(self):
        rx = band.Reassembler(); rx.key = bytes(range(16))
        enc = band.aes(bytes(b ^ 7 for b in rx.key), b"hello".ljust(16, b"\0"))
        self.assertEqual(rx.feed(b"\x03\x0f\0\x07\0" + struct.pack("<IH", 5, 0xA0) + enc), (0xA0, b"hello"))
    def test_remove(self):
        class Fake:
            def __init__(self): self.q, self.apps, self.sent = asyncio.Queue(), {7834417: "1.0.0", 7834418: "2.4.0", 166110001: "1.0"}, []
            async def send(self, ep, p):
                self.sent.append(p); assert ep == 0xA0
                if p[2] == 3: assert len(p) == 20; self.apps.pop(struct.unpack_from("<I", p, 16)[0])
                if p[2] == 1: self.q.put_nowait((ep, b"\x02\x00\x01" + bytes(13) + ";".join(f"{i:08x}-{v}" for i, v in self.apps.items()).encode() + b"\0"))
        async def go():
            f = Fake(); await install.remove_app(f, 7834417); self.assertEqual(sorted(f.apps), [7834418, 166110001])
            with self.assertRaises(ValueError): await install.remove_app(f, 166110001)
        asyncio.run(go())
    def test_icon(self): self.assertEqual(len(build.icon()), 18 + 46 + 1024 + 10000)
unittest.main()
