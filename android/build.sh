#!/bin/bash
# Builds dist/pixelpet-nav.apk with the plain SDK tools, no Gradle.
set -euo pipefail
cd "$(dirname "$0")"
SDK=${ANDROID_HOME:-/opt/homebrew/share/android-commandlinetools}
T=$SDK/build-tools/36.0.0 JAR=$SDK/platforms/android-36/android.jar
JAVA=${JAVA_HOME:-/opt/homebrew/opt/openjdk@17}/bin
export PATH=$JAVA:$PATH
OUT=$(mktemp -d); trap 'rm -rf "$OUT"' EXIT
mkdir "$OUT/c" "$OUT/t"
javac -d "$OUT/t" src/id/pixelpet/nav/{Step,Pace,Wire}.java test/StepTest.java && java -cp "$OUT/t" id.pixelpet.nav.StepTest
"$T/aapt2" compile --dir res -o "$OUT/res.zip"
"$T/aapt2" link -I "$JAR" --manifest AndroidManifest.xml --java "$OUT/gen" -o "$OUT/a.apk" "$OUT/res.zip"
javac -Xlint:-options -source 11 -target 11 -cp "$JAR" -d "$OUT/c" $(find src "$OUT/gen" -name '*.java') 2>&1 | grep -v "^Note:" || true
"$T/d8" --lib "$JAR" --min-api 26 --output "$OUT" $(find "$OUT/c" -name '*.class')
(cd "$OUT" && zip -q a.apk classes.dex)
"$T/zipalign" -f 4 "$OUT/a.apk" "$OUT/b.apk"
[ -f debug.keystore ] || keytool -genkeypair -keystore debug.keystore -storepass android -alias k -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=PixelPet" 2>/dev/null
mkdir -p ../dist
"$T/apksigner" sign --ks debug.keystore --ks-pass pass:android --out ../dist/pixelpet-nav.apk "$OUT/b.apk"
rm -f ../dist/pixelpet-nav.apk.idsig
ls -l ../dist/pixelpet-nav.apk
