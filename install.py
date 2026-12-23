"""List apps on the band, or install a mini app package.

  python install.py list
  python install.py dist/counter.bin [--replace]
  python install.py remove <app id>

Only small mini app packages are accepted. Firmware is always refused.
"""
import asyncio
import io
import json
import struct
import sys
import zipfile
import zlib
from pathlib import Path

from band import KEY_FILE, Band, find_band

EP_APPS = 0x00A0
FW_CONTROL = "00001531-0000-3512-2118-0009af100700"
FW_DATA = "00001532-0000-3512-2118-0009af100700"
BATTERY = "00002a19-0000-1000-8000-00805f9b34fb"
TYPE_APP = 8
MAX_SIZE = 576 * 1024                                    # our own guard; the band refuses by itself when it is full
OURS = (7834417, 7834418)                                 # counter, PixelPet
MIN_BATTERY = 30
ERRORS = {0x47: "not enough free space", 0x22: "battery too low"}


def check_package(data):
    """Return the app id, or raise ValueError if this is not a plain mini app."""
    if len(data) > MAX_SIZE:
        raise ValueError("package too large for a mini app")
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        if z.testzip():
            raise ValueError("corrupt zip")
        names = z.namelist()
        if any("firmware" in n.lower() or n.upper().startswith("META/") for n in names):
            raise ValueError("this looks like firmware, refusing")
        meta = json.loads(z.read("app.json"))
        if meta["app"]["appType"] != "app":
            raise ValueError("not a mini app")
        need = ["app.js", "assets/" + meta["app"]["icon"]]
        need += [p + ".js" for p in meta["module"]["page"]["pages"]]
        missing = [n for n in need if n not in names]
        if missing:
            raise ValueError(f"missing files: {missing}")
        return int(meta["app"]["appId"])
    except (zipfile.BadZipFile, KeyError) as e:
        raise ValueError(f"not a valid package: {e!r}")


async def list_apps(band):
    await band.send(EP_APPS, bytes([2, 1, 1]) + bytes(13))
    while True:
        ep, p = await asyncio.wait_for(band.q.get(), 10)
        if ep == EP_APPS and len(p) >= 16 and p[:3] == b"\x02\x00\x01":
            text = p[16:].split(b"\0")[0].decode(errors="replace")
            pairs = (e.split("-", 1) for e in text.split(";") if "-" in e)
            return {int(i, 16): v for i, v in pairs}


async def remove_app(band, app_id):
    """Delete one of our own apps. Frame as in Gadgetbridge's ZeppOsAppsService."""
    if app_id not in OURS:
        raise ValueError(f"{app_id} is not ours, refusing")
    if app_id not in await list_apps(band):
        return print(f"{app_id} is not on the band")
    await band.send(EP_APPS, bytes([2, 1, 3]) + bytes(13) + struct.pack("<I", app_id))
    await asyncio.sleep(4)
    print("STILL THERE" if app_id in await list_apps(band) else f"REMOVED {app_id}")


async def upload(client, data, pause=0.01):
    q = asyncio.Queue()
    await client.start_notify(FW_CONTROL, lambda _, d: q.put_nowait(bytes(d)))

    async def cmd(payload):
        await client.write_gatt_char(FW_CONTROL, payload, response=True)

    async def reply(expected, wait=20):
        while True:
            r = await asyncio.wait_for(q.get(), wait)
            if len(r) < 3 or r[0] != 0x10:
                continue
            progress = r[1] == 0xD4 and len(r) >= 6
            if r[2] != 1 and not progress:
                raise RuntimeError(f"band refused step 0x{r[1]:02x}: {ERRORS.get(r[2], hex(r[2]))}")
            if r[1] != expected:
                raise RuntimeError(f"expected 0x{expected:02x}, got {r.hex()}")
            return r

    try:
        await cmd(b"\xd0")
        chunk = struct.unpack_from("<H", await reply(0xD0), 4)[0]
        if not chunk:
            raise RuntimeError("band reported a zero chunk size")
        await cmd(struct.pack("<BBIIHBB", 0xD2, TYPE_APP, len(data), zlib.crc32(data), chunk, 0, 0xFF))
        await reply(0xD2)
        await cmd(b"\xd3\x01")
        await reply(0xD3)
        offset, packet = 0, client.mtu_size - 3
        while offset < len(data):
            block = data[offset:offset + chunk]
            for i in range(0, len(block), packet):
                await client.write_gatt_char(FW_DATA, block[i:i + packet], response=False)
                await asyncio.sleep(pause)
            new = struct.unpack_from("<I", await reply(0xD4), 2)[0]
            if new != offset + len(block):
                raise RuntimeError(f"band received {new} bytes, expected {offset + len(block)}")
            offset = new
            print(f"sent {offset}/{len(data)}")
        await cmd(b"\xd5")
        await reply(0xD5)
        await cmd(b"\xd6")
        await reply(0xD6, 240)                           # the band unpacks every file here
    finally:
        await client.stop_notify(FW_CONTROL)


async def main(args):
    from bleak import BleakClient
    data = app_id = None
    if args[0] not in ("list", "remove"):
        data = Path(args[0]).read_bytes()
        app_id = check_package(data)
    dev = await find_band()
    async with BleakClient(dev, timeout=15) as c:
        band = Band(c)
        await band.login(bytes.fromhex(KEY_FILE.read_text().strip()))
        apps = await list_apps(band)
        print("on band:", ", ".join(f"{i}@{v}" for i, v in sorted(apps.items())) or "(none)")
        if args[0] == "remove":
            return await remove_app(band, int(args[1]))
        if data is None:
            return
        if app_id in apps and "--replace" not in args:
            raise SystemExit(f"app id {app_id} is already on the band, use --replace to update it")
        level = (await c.read_gatt_char(BATTERY))[0]
        if level < MIN_BATTERY:
            raise SystemExit(f"battery {level}%, charge to at least {MIN_BATTERY}% first")
        await upload(c, data)
        print("upload accepted")
        await asyncio.sleep(2)
        apps = await list_apps(band)
        print(f"INSTALLED {apps[app_id]}" if app_id in apps else "WARNING: app is not in the band's list")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    asyncio.run(asyncio.wait_for(main(sys.argv[1:]), 480))
