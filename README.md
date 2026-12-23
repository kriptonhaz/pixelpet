# PixelPet

A pixel art virtual pet for the Xiaomi Smart Band 7, installed straight from a computer over Bluetooth.

![Screens](docs/pixelpet-ikon-baru.png)

- Eight species that hatch, grow, evolve and can die. Pets hatched after dark become night pets.
- Food, medicine, reminders, three mini games, daily quests and an album.
- Wild monsters on walks, with turn-based battles and skills.
- Live weather behind the pet, and a forecast screen.
- Directions from Google Maps, sent by the small Android companion in `android/`.

## Layout

| Path | What it is |
| --- | --- |
| `apps/pet` | The band app (Zepp OS 1.0) |
| `apps/counter` | A minimal example app |
| `desain` | Python code that draws every picture |
| `build.py` | Builds `dist/<app>.bin` |
| `band.py`, `install.py` | Bluetooth login and app install; firmware is refused |
| `android` | PixelPet Nav, the Android companion |
| `tests` | Rules, screens and installer tests |

## Build and test

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
python3 build.py pet
python3 build.py counter
node tests/test_pet.js
node tests/test_wild.js
.venv/bin/python tests/test_install.py
```

## Install on a band

Put your own band's details in two files next to `band.py`. Git ignores both, and the key must stay private.

- `.auth_key`: the band's auth key, 32 hex digits
- `.band_address`: its Bluetooth address

Turn off Bluetooth on the phone, then:

```sh
.venv/bin/python install.py list
.venv/bin/python install.py dist/pet.bin --replace
```

The companion is built with `android/build.sh`, which needs the Android SDK tools and JDK 17.

This is an unofficial hobby project, not affiliated with Xiaomi or Zepp. Use it at your own risk.
