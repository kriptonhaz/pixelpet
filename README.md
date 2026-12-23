# PixelPet

A pixel art virtual pet for the Xiaomi Smart Band 7, installed straight from a computer over Bluetooth.

[![PixelPet demo: hatching, battles, evolution and the monsters](docs/pixelpet-demo.gif)](docs/pixelpet-demo.mp4)

Every band and phone screen here is recorded from the real apps. [Sharper version with sound](docs/pixelpet-demo.mp4).

**Download:** [pet.bin](https://github.com/kriptonhaz/pixelpet/releases/latest/download/pet.bin) for the band and [pixelpet-link.apk](https://github.com/kriptonhaz/pixelpet/releases/latest/download/pixelpet-link.apk) for Android, from the [latest release](https://github.com/kriptonhaz/pixelpet/releases/latest).

## Features

- **Raise it.** Eight species that hatch, get hungry, fall ill, evolve and can die, in 80 forms. How you care for a pet decides its adult form, and an egg that hatches after dark becomes a night pet.
- **Battle on walks.** Your real steps lead to 64 kinds of wild monsters, with elements, skills, five rarities and a weekly boss. A pet that loses is gone for good.
- **Play.** Three mini games, daily quests, eggs to collect and an album to fill.
- **Weather.** The sky behind the pet follows the weather outside, and there is a forecast screen.
- **On your phone too.** [PixelPet Link](#pixelpet-link-android-companion) shows your pet live from the band, with the Pixiary, an album of every monster and pet you have met.
- **Directions.** Google Maps turns on the band. This one needs PixelPet Link.

![Screens](docs/pixelpet-ikon-baru.png)

## What each feature needs

| Feature | Band only | Mi Fitness on the phone | PixelPet Link on the phone |
| --- | :---: | :---: | :---: |
| Pet, games, walks, battles, quests, album | ✅ | | |
| Weather and forecast from Mi Fitness | | ✅ | |
| Weather and forecast from Samsung Weather | | ✅ | ✅ |
| Your pet and the Pixiary on the phone | | ✅ | ✅ |
| Turn-by-turn directions | | ✅ | ✅ |
| Song title and dancing pet (not working yet) | | ✅ | ✅ |

## PixelPet Link (Android companion)

An optional Android app, called PixelPet Nav before version 3. The game on the band works without it.

- **Pet.** Your pet with its health, XP, age, wins and steps. It follows the band live while PixelPet is open there, and shows the last known state otherwise. The phone only shows the pet: care and battles happen on the band.
- **Pixiary.** All 64 monsters, 80 pet forms and your past pets. The ones you have not met are silhouettes with a hint.
- **Navigate.** Sends the current Google Maps turn to the band.
- **Settings.** Weather from Samsung Weather or from Mi Fitness. Only the PixelPet screens change, not the band's own weather.

**You need**

- An Android phone with Android 8.0 or newer. There is no iPhone version.
- PixelPet 2.7 or newer on the band.
- Mi Fitness, paired and connected to the band. PixelPet Link uses that Bluetooth link and does not work without it.
- For directions: Google Maps with its notifications turned on, in English or Indonesian.
- For Samsung weather: a Samsung phone with Samsung Weather. Tested on one Galaxy phone.

**Permissions**

| Permission | Why |
| --- | --- |
| Notification access | To read the turn from Google Maps, and the title of the song that is playing. Notifications of other apps are ignored. |
| Nearby devices (Bluetooth) | To talk to the band. |
| Samsung weather | Only for weather from Samsung Weather. Samsung phones ask for it when you allow it in Settings. |
| Notifications | Only for the optional "also send as a notification" switch. |

It has no internet permission, so nothing it reads can leave the phone through it.

**Install it**

Download [pixelpet-link.apk](https://github.com/kriptonhaz/pixelpet/releases/latest/download/pixelpet-link.apk) on the phone and open it. Android asks you to allow installs from that source, because the app is not on the Play Store.

**Or build it yourself**

You need the Android SDK (platform 36 and build tools 36.0.0) and JDK 17. Set `ANDROID_HOME` and `JAVA_HOME` if they are not in the Homebrew folders.

```sh
android/build.sh
adb install -r dist/pixelpet-link.apk
```

The first build makes its own signing key, `android/debug.keystore`. Keep it: Android only accepts an update signed with the same key, so uninstall the downloaded version before installing your own build. Build the band app first, because the phone app takes its pictures from `dist/pet.bin`.

**Use it**

1. Open PixelPet Link and allow nearby devices. Allow notification access for directions, and Samsung weather in **Settings** if you want it.
2. Open PixelPet on the band and keep its screen on for a few seconds. Your pet appears on the phone.
3. For directions, start navigation in Google Maps while PixelPet is open on the band. **More > Navigate** opens the same screen by hand.

## Layout

| Path | What it is |
| --- | --- |
| `apps/pet` | The band app (Zepp OS 1.0) |
| `apps/counter` | A minimal example app |
| `desain` | Python code that draws every picture |
| `build.py` | Builds `dist/<app>.bin` |
| `band.py`, `install.py` | Bluetooth login and app install; firmware is refused |
| `android` | PixelPet Link, the Android companion |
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

The band clips come from the app itself, and the tune is made in `video/music.py`. The clips in `video/phone` are the real phone app with a sample pet, replaying what the band code said in the same scene. It needs Pillow, numpy and ffmpeg.

```sh
python3 build.py pet
node video/record.js /tmp/pixelpet-film 33
python3 video/media.py /tmp/pixelpet-film
python3 video/music.py
python3 video/make.py
cd video && npm run check && npm run render
```

This is an unofficial hobby project, not affiliated with Xiaomi or Zepp. Use it at your own risk.
