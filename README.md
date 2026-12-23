# PixelPet

A pixel art virtual pet for the Xiaomi Smart Band 7, installed straight from a computer over Bluetooth.

[![PixelPet demo: hatching, battles, evolution and the monsters](docs/pixelpet-demo.gif)](docs/pixelpet-demo.mp4)

Every band screen here is recorded from the real app code. [Sharper version with sound](docs/pixelpet-demo.mp4).

**Download:** [pet.bin](https://github.com/kriptonhaz/pixelpet/releases/latest/download/pet.bin) for the band and [pixelpet-nav.apk](https://github.com/kriptonhaz/pixelpet/releases/latest/download/pixelpet-nav.apk) for Android, from the [latest release](https://github.com/kriptonhaz/pixelpet/releases/latest).

## Features

- **Raise it.** Eight species that hatch, get hungry, fall ill, evolve and can die, in 80 forms. How you care for a pet decides its adult form, and an egg that hatches after dark becomes a night pet.
- **Battle on walks.** Your real steps lead to 64 kinds of wild monsters, with elements, skills, five rarities and a weekly boss. A pet that loses is gone for good.
- **Play.** Three mini games, daily quests, eggs to collect and an album to fill.
- **Weather.** The sky behind the pet follows the weather outside, and there is a forecast screen.
- **Directions.** Google Maps turns on the band. This one needs [PixelPet Nav](#pixelpet-nav-android-companion).

![Screens](docs/pixelpet-ikon-baru.png)

## What each feature needs

| Feature | Band only | Mi Fitness on the phone | PixelPet Nav on the phone |
| --- | :---: | :---: | :---: |
| Pet, games, walks, battles, quests, album | ✅ | | |
| Weather and forecast | | ✅ | |
| Turn-by-turn directions | | ✅ | ✅ |
| Song title and dancing pet (not working yet) | | ✅ | ✅ |

## PixelPet Nav (Android companion)

A small Android app, `id.pixelpet.nav`, that reads the current turn from the Google Maps notification and sends it to PixelPet on the band. Without it, only the Navigate screen has nothing to show.

**You need**

- An Android phone with Android 8.0 or newer. There is no iPhone version.
- Mi Fitness, paired and connected to the band. PixelPet Nav uses that Bluetooth link and does not open one of its own.
- Google Maps with its notifications turned on, in English or Indonesian.

**Permissions**

| Permission | Why |
| --- | --- |
| Notification access | To read the turn from Google Maps, and the title of the song that is playing. Notifications of other apps are ignored. |
| Nearby devices (Bluetooth) | To send the turn to the band. |
| Notifications | Only for the optional "also send as a notification" switch. |

It has no internet permission, so nothing it reads can leave the phone through it.

**Install it**

Download [pixelpet-nav.apk](https://github.com/kriptonhaz/pixelpet/releases/latest/download/pixelpet-nav.apk) on the phone and open it. Android asks you to allow installs from that source, because the app is not on the Play Store.

**Or build it yourself**

You need the Android SDK (platform 36 and build tools 36.0.0) and JDK 17. Set `ANDROID_HOME` and `JAVA_HOME` if they are not in the Homebrew folders.

```sh
android/build.sh
adb install -r dist/pixelpet-nav.apk
```

The first build makes its own signing key, `android/debug.keystore`. Keep it: Android only accepts an update signed with the same key, so uninstall the downloaded version before installing your own build.

**Use it**

1. Open PixelPet Nav, allow notification access and nearby devices. The app is in Indonesian.
2. On the band, open PixelPet and tap **More**, then **Navigate**.
3. Start navigation in Google Maps on the phone.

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
| `video` | Source of the demo video (HyperFrames) |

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

Turn off Bluetooth on the phone. To install the downloaded `pet.bin` instead of your own build, put it in `dist/`. Then:

```sh
.venv/bin/python install.py list
.venv/bin/python install.py dist/pet.bin --replace
```

Then turn the phone's Bluetooth back on and wait for Mi Fitness to connect.

## Demo video

The clips come from the app itself, and the tune is made in `video/music.py`. It needs Pillow, numpy and ffmpeg.

```sh
python3 build.py pet
node video/record.js /tmp/pixelpet-film 33
python3 video/media.py /tmp/pixelpet-film
python3 video/music.py
python3 video/make.py
cd video && npm run check && npm run render
```

This is an unofficial hobby project, not affiliated with Xiaomi or Zepp. Use it at your own risk.
